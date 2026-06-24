import {
  CognitoUserPool,
  CognitoUser,
  CognitoUserAttribute,
  AuthenticationDetails,
  CognitoRefreshToken,
} from 'amazon-cognito-identity-js'
import { COGNITO_CONFIG } from './config'

const userPool = new CognitoUserPool({
  UserPoolId: COGNITO_CONFIG.userPoolId,
  ClientId: COGNITO_CONFIG.clientId,
})

let pendingPasswordChange = null

export function authenticateUser(username, password) {
  return new Promise((resolve, reject) => {
    const cognitoUser = new CognitoUser({ Username: username, Pool: userPool })
    const authDetails = new AuthenticationDetails({ Username: username, Password: password })

    cognitoUser.authenticateUser(authDetails, {
      onSuccess(session) {
        saveSession(username, session)
        resolve(session)
      },
      onFailure(err) {
        reject(err)
      },
      newPasswordRequired(userAttributes) {
        pendingPasswordChange = { cognitoUser, userAttributes }
        reject({ code: 'NewPasswordRequired', message: '비밀번호 변경이 필요합니다.' })
      },
    })
  })
}

export function completeNewPassword(newPassword) {
  return new Promise((resolve, reject) => {
    if (!pendingPasswordChange) {
      reject(new Error('비밀번호 변경 세션이 없습니다.'))
      return
    }
    const { cognitoUser } = pendingPasswordChange
    cognitoUser.completeNewPasswordChallenge(newPassword, {}, {
      onSuccess(session) {
        saveSession(cognitoUser.getUsername(), session)
        pendingPasswordChange = null
        resolve(session)
      },
      onFailure(err) { reject(err) },
    })
  })
}

function saveSession(username, session) {
  localStorage.setItem('cognitoSession', JSON.stringify({
    username,
    accessToken: session.getAccessToken().getJwtToken(),
    idToken: session.getIdToken().getJwtToken(),
    refreshToken: session.getRefreshToken().getToken(),
    expiresAt: session.getAccessToken().getExpiration() * 1000,
  }))

  // 로그인 시간 기록 (custom:lastLogin)
  try {
    const cognitoUser = userPool.getCurrentUser()
    if (cognitoUser) {
      cognitoUser.getSession((err, sess) => {
        if (!err && sess) {
          const attr = new CognitoUserAttribute({
            Name: 'custom:lastLogin',
            Value: new Date().toISOString(),
          })
          cognitoUser.updateAttributes([attr], () => {})
        }
      })
    }
  } catch (e) {
    console.warn('Failed to update lastLogin:', e)
  }
}

export function getSession() {
  try {
    const data = localStorage.getItem('cognitoSession')
    if (!data) return null
    return JSON.parse(data)
  } catch { return null }
}

export function isAuthenticated() {
  const session = getSession()
  if (!session) return false
  // Access Token 만료 여부만 확인 (갱신은 fetchWithAuth에서 처리)
  // Refresh Token이 있으면 갱신 가능하므로 true 유지
  if (!session.refreshToken) {
    if (Date.now() >= session.expiresAt) {
      localStorage.removeItem('cognitoSession')
      return false
    }
  }
  return true
}

export function isTokenExpired() {
  const session = getSession()
  if (!session) return true
  return Date.now() >= session.expiresAt
}

export function getIdToken() {
  const session = getSession()
  return session?.idToken || null
}

export function getCurrentUsername() {
  const session = getSession()
  return session?.username || null
}

export function getUserGroups() {
  const token = getIdToken()
  if (!token) return []
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload['cognito:groups'] || []
  } catch { return [] }
}

export function isAdmin() {
  return getUserGroups().includes('admin')
}

export function getAuthHeaders() {
  const token = getIdToken()
  if (!token) throw new Error('No authentication token available')
  return {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json',
  }
}

export async function refreshToken() {
  const session = getSession()
  if (!session) throw new Error('No session found')

  return new Promise((resolve, reject) => {
    const cognitoUser = new CognitoUser({ Username: session.username, Pool: userPool })
    const token = new CognitoRefreshToken({ RefreshToken: session.refreshToken })

    cognitoUser.refreshSession(token, (err, newSession) => {
      if (err) {
        logout()
        reject(err)
        return
      }
      saveSession(session.username, newSession)
      resolve(newSession)
    })
  })
}

export function logout() {
  localStorage.clear()
  window.location.href = '/login'
}

export function changePassword(oldPassword, newPassword) {
  return new Promise((resolve, reject) => {
    const cognitoUser = userPool.getCurrentUser()
    if (!cognitoUser) { reject(new Error('로그인이 필요합니다.')); return }

    cognitoUser.getSession((err, session) => {
      if (err) { reject(err); return }
      cognitoUser.changePassword(oldPassword, newPassword, (err, result) => {
        if (err) reject(err)
        else resolve(result)
      })
    })
  })
}

export function forgotPassword(email) {
  return new Promise((resolve, reject) => {
    const cognitoUser = new CognitoUser({ Username: email, Pool: userPool })
    cognitoUser.forgotPassword({
      onSuccess: (data) => resolve(data),
      onFailure: (err) => reject(err),
    })
  })
}

export function confirmForgotPassword(email, code, newPassword) {
  return new Promise((resolve, reject) => {
    const cognitoUser = new CognitoUser({ Username: email, Pool: userPool })
    cognitoUser.confirmPassword(code, newPassword, {
      onSuccess: () => resolve(),
      onFailure: (err) => reject(err),
    })
  })
}
