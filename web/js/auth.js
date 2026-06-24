// Cognito 설정 (실제 값으로 교체 필요)
const COGNITO_CONFIG = {
    region: 'ap-northeast-2',
    userPoolId: 'ap-northeast-2_REDACTED',
    clientId: 'REDACTED_CLIENT_ID'
};

// Cognito User Pool 및 Client 설정
const poolData = {
    UserPoolId: COGNITO_CONFIG.userPoolId,
    ClientId: COGNITO_CONFIG.clientId
};

const userPool = new AmazonCognitoIdentity.CognitoUserPool(poolData);

// 현재 로그인된 사용자 정보
let currentUser = null;
let currentSession = null;

/**
 * 사용자 인증
 */
function authenticateUser(username, password) {
    return new Promise((resolve, reject) => {
        const authenticationData = {
            Username: username,
            Password: password
        };
        
        const authenticationDetails = new AmazonCognitoIdentity.AuthenticationDetails(authenticationData);
        
        const userData = {
            Username: username,
            Pool: userPool
        };
        
        const cognitoUser = new AmazonCognitoIdentity.CognitoUser(userData);
        
        cognitoUser.authenticateUser(authenticationDetails, {
            onSuccess: function(session) {
                console.log('Authentication successful');
                currentUser = cognitoUser;
                currentSession = session;
                
                // 세션 정보를 localStorage에 저장
                localStorage.setItem('cognitoSession', JSON.stringify({
                    username: username,
                    accessToken: session.getAccessToken().getJwtToken(),
                    idToken: session.getIdToken().getJwtToken(),
                    refreshToken: session.getRefreshToken().getToken(),
                    expiresAt: session.getAccessToken().getExpiration() * 1000
                }));
                
                // 로그인 성공 후 사용자의 진행 중인 Job 목록 복원
                loadUserJobs(session.getIdToken().getJwtToken()).catch(err => {
                    console.warn('Failed to load user jobs:', err);
                });
                
                resolve(session);
            },
            onFailure: function(err) {
                console.error('Authentication failed:', err);
                reject(err);
            },
            newPasswordRequired: function(userAttributes, requiredAttributes) {
                // 새 비밀번호가 필요한 경우 (첫 로그인)
                console.log('New password required');
                
                // cognitoUser를 전역으로 저장하여 나중에 사용
                window.pendingPasswordChange = {
                    cognitoUser: cognitoUser,
                    userAttributes: userAttributes
                };
                
                // 비밀번호 변경이 필요함을 알림
                reject({ code: 'NewPasswordRequired', message: '비밀번호 변경이 필요합니다.' });
            }
        });
    });
}

/**
 * 현재 사용자가 인증되었는지 확인
 */
function isAuthenticated() {
    const sessionData = localStorage.getItem('cognitoSession');
    if (!sessionData) {
        return false;
    }
    
    try {
        const session = JSON.parse(sessionData);
        const now = Date.now();
        
        // 토큰이 만료되었는지 확인
        if (now >= session.expiresAt) {
            localStorage.removeItem('cognitoSession');
            return false;
        }
        
        return true;
    } catch (error) {
        console.error('Error checking authentication:', error);
        localStorage.removeItem('cognitoSession');
        return false;
    }
}

/**
 * 현재 세션 정보 가져오기
 */
function getCurrentSession() {
    const sessionData = localStorage.getItem('cognitoSession');
    if (!sessionData) {
        return null;
    }
    
    try {
        return JSON.parse(sessionData);
    } catch (error) {
        console.error('Error parsing session data:', error);
        return null;
    }
}

/**
 * 현재 사용자명 가져오기
 */
function getCurrentUsername() {
    const session = getCurrentSession();
    return session ? session.username : null;
}

// 전역으로 노출
window.getCurrentUsername = getCurrentUsername;
window.getAuthHeaders = getAuthHeaders;
window.refreshToken = refreshToken;

/**
 * 액세스 토큰 가져오기
 */
function getAccessToken() {
    const session = getCurrentSession();
    return session ? session.accessToken : null;
}

/**
 * ID 토큰 가져오기
 */
function getIdToken() {
    const session = getCurrentSession();
    if (session && session.idToken) {
        return session.idToken;
    }
    return null;
}

/**
 * 사용자 그룹 확인
 */
function getUserGroups() {
    const token = getIdToken();
    if (!token) return [];
    
    try {
        // JWT 토큰 디코딩 (payload 부분)
        const payload = JSON.parse(atob(token.split('.')[1]));
        return payload['cognito:groups'] || [];
    } catch (error) {
        console.error('Failed to decode token:', error);
        return [];
    }
}

/**
 * 관리자 권한 확인
 */
function isAdmin() {
    const groups = getUserGroups();
    return groups.includes('admin');
}

/**
 * 새 비밀번호 설정 완료
 */
function completeNewPassword(newPassword) {
    return new Promise((resolve, reject) => {
        if (!window.pendingPasswordChange) {
            reject(new Error('비밀번호 변경 세션이 없습니다.'));
            return;
        }
        
        const { cognitoUser, userAttributes } = window.pendingPasswordChange;
        
        cognitoUser.completeNewPasswordChallenge(newPassword, {}, {
            onSuccess: function(session) {
                console.log('Password change successful');
                currentUser = cognitoUser;
                currentSession = session;
                
                localStorage.setItem('cognitoSession', JSON.stringify({
                    username: cognitoUser.getUsername(),
                    accessToken: session.getAccessToken().getJwtToken(),
                    idToken: session.getIdToken().getJwtToken(),
                    refreshToken: session.getRefreshToken().getToken(),
                    expiresAt: session.getAccessToken().getExpiration() * 1000
                }));
                
                delete window.pendingPasswordChange;
                resolve(session);
            },
            onFailure: function(err) {
                console.error('Password change failed:', err);
                reject(err);
            }
        });
    });
}

/**
 * 로그아웃
 */
function logout() {
    // localStorage 완전 클리어 (그룹 정보 갱신을 위해)
    localStorage.clear();
    
    // Cognito에서 로그아웃
    if (currentUser) {
        currentUser.signOut();
    }
    
    // 로그인 페이지로 이동
    window.location.href = 'login.html';
}

/**
 * 토큰 갱신
 */
function refreshToken() {
    return new Promise((resolve, reject) => {
        const sessionData = getCurrentSession();
        if (!sessionData) {
            reject(new Error('No session found'));
            return;
        }
        
        const userData = {
            Username: sessionData.username,
            Pool: userPool
        };
        
        const cognitoUser = new AmazonCognitoIdentity.CognitoUser(userData);
        const refreshToken = new AmazonCognitoIdentity.CognitoRefreshToken({
            RefreshToken: sessionData.refreshToken
        });
        
        cognitoUser.refreshSession(refreshToken, (err, session) => {
            if (err) {
                console.error('Token refresh failed:', err);
                logout(); // 토큰 갱신 실패 시 로그아웃
                reject(err);
                return;
            }
            
            // 새로운 세션 정보 저장
            localStorage.setItem('cognitoSession', JSON.stringify({
                username: sessionData.username,
                accessToken: session.getAccessToken().getJwtToken(),
                idToken: session.getIdToken().getJwtToken(),
                refreshToken: session.getRefreshToken().getToken(),
                expiresAt: session.getAccessToken().getExpiration() * 1000
            }));
            
            currentSession = session;
            resolve(session);
        });
    });
}

/**
 * API 호출을 위한 인증 헤더 생성
 */
function getAuthHeaders() {
    const token = getIdToken();
    if (!token) {
        throw new Error('No authentication token available');
    }
    
    return {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    };
}

// 전역으로 노출
window.getAuthHeaders = getAuthHeaders;

/**
 * 사용자의 진행 중인 Job 목록 로드
 */
async function loadUserJobs(idToken) {
    try {
        const API_BASE_URL = 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod';
        
        const response = await fetch(`${API_BASE_URL}/my-jobs`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${idToken}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to load jobs: ${response.status}`);
        }
        
        const data = await response.json();
        console.log(`Loaded ${data.count} jobs for user ${data.username}`);
        
        // 진행 중인 Job들을 복원
        if (data.jobs && data.jobs.length > 0) {
            data.jobs.forEach(job => {
                // COMPLETED, FAILED, Terminated 상태는 제외
                if (job.status !== 'COMPLETED' && 
                    job.status !== 'FAILED' && 
                    job.status !== 'Terminated' && 
                    job.status !== 'TERMINATED') {
                    console.log(`Restoring job: ${job.jobId} (${job.progress}%)`);
                    
                    // main.js의 startJobMonitoring 함수가 있으면 호출
                    if (typeof window.startJobMonitoring === 'function') {
                        window.startJobMonitoring(job.jobId, job);
                    }
                }
            });
        }
        
        return data;
    } catch (error) {
        console.error('Error loading user jobs:', error);
        throw error;
    }
}

// 전역으로 노출
window.loadUserJobs = loadUserJobs;

/**
 * 인증이 필요한 페이지에서 사용할 초기화 함수
 */
function initializeAuth() {
    if (!isAuthenticated()) {
        window.location.href = 'login.html';
        return false;
    }
    
    // 사용자명 표시
    const usernameElement = document.getElementById('username');
    if (usernameElement) {
        usernameElement.textContent = getCurrentUsername();
    }
    
    // 로그아웃 버튼 이벤트 리스너
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logout);
    }
    
    // 페이지 로드 시 진행 중인 Job 복원
    const session = JSON.parse(localStorage.getItem('cognitoSession'));
    if (session && session.idToken) {
        loadUserJobs(session.idToken).catch(err => {
            console.warn('Failed to restore jobs on page load:', err);
        });
    }
    
    return true;
}
