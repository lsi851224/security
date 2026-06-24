import { API_CONFIG } from './config'
import { getAuthHeaders, refreshToken, logout, isTokenExpired } from './auth'

export async function fetchWithAuth(url, options = {}) {
  try {
    // 토큰 만료 임박 시 사전 갱신 (API 호출 전)
    if (isTokenExpired()) {
      try { await refreshToken() } catch { logout(); return }
    }

    const headers = getAuthHeaders()
    const fullUrl = API_CONFIG.baseUrl + url

    const response = await fetch(fullUrl, {
      ...options,
      headers: { ...headers, ...options.headers },
    })

    if (!response.ok) {
      const errorText = await response.text()

      if (response.status === 401) {
        // 토큰 만료 → 갱신 후 재시도
        await refreshToken()
        const newHeaders = getAuthHeaders()
        const retry = await fetch(fullUrl, {
          ...options,
          headers: { ...newHeaders, ...options.headers },
        })
        if (!retry.ok) throw new Error(`HTTP ${retry.status}: ${retry.statusText}`)
        return await retry.json()
      }

      if (response.status === 403) {
        try {
          return JSON.parse(errorText)
        } catch {
          throw new Error(`HTTP 403: ${errorText}`)
        }
      }

      // 서버가 JSON 에러 메시지를 보낸 경우 message 우선 사용
      try {
        const errJson = JSON.parse(errorText)
        if (errJson.message || errJson.error) {
          throw new Error(errJson.message || errJson.error)
        }
      } catch (e) {
        if (e instanceof Error && e.message && !e.message.startsWith('HTTP')) throw e
      }

      throw new Error(`HTTP ${response.status}: ${response.statusText} - ${errorText}`)
    }

    return await response.json()
  } catch (error) {
    if (error.name === 'AbortError') throw error
    console.error('[fetchWithAuth]', error)
    throw error
  }
}

// 계정 목록
export function loadAccounts() {
  return fetchWithAuth(API_CONFIG.endpoints.listAccounts)
}

// 점검 시작 (Fargate)
export function startAudit(config) {
  return fetchWithAuth(API_CONFIG.endpoints.startAuditFargate, {
    method: 'POST',
    body: JSON.stringify(config),
  })
}

// 상태 확인
export function checkStatus(jobId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.checkStatus}/${jobId}`)
}

// 결과 조회
export function getResults(jobId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.getResults}/${jobId}`)
}

// 작업 히스토리
export function loadJobs({ days = 7, all = false } = {}) {
  const allParam = all ? '&all=true' : ''
  return fetchWithAuth(`${API_CONFIG.endpoints.myJobs}?t=${Date.now()}&days=${days}${allParam}`)
}

// 스캔 중단
export function terminateScan(jobId) {
  return fetchWithAuth(API_CONFIG.endpoints.terminateScan, {
    method: 'POST',
    body: JSON.stringify({ jobId }),
  })
}

// 작업 삭제
export function deleteJob(jobId, username, admin) {
  return fetchWithAuth(API_CONFIG.endpoints.deleteJob, {
    method: 'POST',
    body: JSON.stringify({ jobId, username, isAdmin: admin }),
  })
}

// 사용자 관리
export function loadUsers() {
  return fetchWithAuth(API_CONFIG.endpoints.manageUsers)
}
export function createUser(data) {
  return fetchWithAuth(API_CONFIG.endpoints.manageUsers, { method: 'POST', body: JSON.stringify(data) })
}
export function deleteUser(username) {
  return fetchWithAuth(`${API_CONFIG.endpoints.manageUsers}/${username}`, { method: 'DELETE' })
}
export function setUserPassword(username, password) {
  return fetchWithAuth(`${API_CONFIG.endpoints.manageUsers}/${username}/set-password`, { method: 'POST', body: JSON.stringify({ password }) })
}
export function resetUserPassword(username) {
  return fetchWithAuth(`${API_CONFIG.endpoints.manageUsers}/${username}/reset-password`, { method: 'POST' })
}
export function promoteUser(username) {
  return fetchWithAuth(`${API_CONFIG.endpoints.manageUsers}/${username}/group`, { method: 'POST', body: JSON.stringify({ group: 'admin' }) })
}
export function toggleUserEnabled(username, enabled) {
  return fetchWithAuth(`${API_CONFIG.endpoints.manageUsers}/${username}/status`, { method: 'PUT', body: JSON.stringify({ enabled }) })
}

// 스케줄 관리
export function loadSchedules() {
  return fetchWithAuth(API_CONFIG.endpoints.schedules)
}
export function createSchedule(data) {
  return fetchWithAuth(API_CONFIG.endpoints.schedules, { method: 'POST', body: JSON.stringify(data) })
}
export function updateSchedule(id, data) {
  return fetchWithAuth(`${API_CONFIG.endpoints.schedules}/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}
export function deleteSchedule(id) {
  return fetchWithAuth(`${API_CONFIG.endpoints.schedules}/${id}`, { method: 'DELETE' })
}
export function runScheduleNow(id) {
  return fetchWithAuth(`${API_CONFIG.endpoints.schedules}/${id}/run`, { method: 'POST' })
}

// 점검 요약
export function getScanSummaries() {
  return fetchWithAuth(API_CONFIG.endpoints.scanSummary)
}
export function getAccountScanSummary(accountId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.scanSummary}/${accountId}`)
}
export function compareScan(jobIdOld, jobIdNew) {
  return fetchWithAuth(API_CONFIG.endpoints.scanCompare, {
    method: 'POST',
    body: JSON.stringify({ jobIdOld, jobIdNew }),
  })
}

// 예외 관리
export function getExceptions(accountId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.exceptions}/${accountId}`)
}
export function uploadExceptions(accountId, exceptions, fileAccountId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.exceptions}/${accountId}/upload`, {
    method: 'POST',
    body: JSON.stringify({ exceptions, accountId: fileAccountId }),
  })
}
export function deleteException(accountId, exceptionKey) {
  return fetchWithAuth(`${API_CONFIG.endpoints.exceptions}/${accountId}`, {
    method: 'DELETE',
    body: JSON.stringify({ exceptionKey }),
  })
}

// ── 점검 신청 (Requests) ──
// 신청 제출은 공개(인증 없음) — fitcloud 등 외부에서 호출하는 흐름을 시뮬레이션
export async function submitRequest(payload) {
  const res = await fetch(API_CONFIG.baseUrl + API_CONFIG.endpoints.requests, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.message || data.error || `HTTP ${res.status}`)
  return data
}

// 신청 목록/승인/반려는 admin (Cognito 인증)
export function listRequests() {
  return fetchWithAuth(API_CONFIG.endpoints.requests)
}
export function approveRequest(requestId) {
  return fetchWithAuth(`${API_CONFIG.endpoints.requests}/${requestId}/approve`, { method: 'POST', body: '{}' })
}
export function rejectRequest(requestId, rejectReason = '') {
  return fetchWithAuth(`${API_CONFIG.endpoints.requests}/${requestId}/reject`, {
    method: 'POST',
    body: JSON.stringify({ rejectReason }),
  })
}
