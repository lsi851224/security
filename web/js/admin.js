// API 엔드포인트 설정
const API_CONFIG = {
    baseUrl: 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod',
    endpoints: {
        users: '/manage-users'
    }
};

let currentEditUser = null;
let allUsers = []; // 전체 사용자 목록 (필터링용)

document.addEventListener('DOMContentLoaded', function() {
    if (!initializeAuth()) {
        return;
    }
    
    // 관리자 권한 확인
    if (!isAdmin()) {
        alert('접근 권한이 없습니다. 관리자만 접근 가능합니다.');
        window.location.href = 'index.html';
        return;
    }
    
    setupEventListeners();
    loadUsers();
});

function setupEventListeners() {
    document.getElementById('addUserBtn').addEventListener('click', showAddUserModal);
    document.getElementById('userForm').addEventListener('submit', handleUserSubmit);
    document.getElementById('passwordForm').addEventListener('submit', handlePasswordSubmit);
    
    // 검색 및 필터
    document.getElementById('searchInput').addEventListener('input', filterUsers);
    document.getElementById('groupFilter').addEventListener('change', filterUsers);
    document.getElementById('statusFilter').addEventListener('change', filterUsers);
    
    // 비밀번호 강도 체크
    document.getElementById('newPassword').addEventListener('input', checkPasswordStrength);
    
    // 모달 외부 클릭 시 닫기
    window.addEventListener('click', function(event) {
        if (event.target.classList.contains('modal')) {
            event.target.style.display = 'none';
        }
    });
}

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

async function fetchAPI(url, options = {}) {
    try {
        const headers = getAuthHeaders();
        const response = await fetch(API_CONFIG.baseUrl + url, {
            ...options,
            headers: {
                ...headers,
                ...options.headers
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || response.statusText);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

async function loadUsers() {
    const tableBody = document.getElementById('usersTableBody');
    
    try {
        allUsers = await fetchAPI(API_CONFIG.endpoints.users);
        
        if (!allUsers || allUsers.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="6" class="no-data">등록된 사용자가 없습니다.</td></tr>';
            return;
        }
        
        displayUsers(allUsers);
        
    } catch (error) {
        console.error('Failed to load users:', error);
        tableBody.innerHTML = `<tr><td colspan="6" class="error">사용자 목록 로드 실패: ${error.message}</td></tr>`;
    }
}

function displayUsers(users) {
    const tableBody = document.getElementById('usersTableBody');
    tableBody.innerHTML = '';
    
    if (users.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="6" class="no-data">검색 결과가 없습니다.</td></tr>';
        return;
    }
    
    users.forEach(user => {
        const row = createUserRow(user);
        tableBody.appendChild(row);
    });
}

function createUserRow(user) {
    const row = document.createElement('tr');
    
    const username = user.username;
    const email = user.email || '-';
    const status = user.status;
    const lastLogin = user.lastLogin 
        ? new Date(user.lastLogin).toLocaleString('ko-KR', { timeZone: 'Asia/Seoul' }) 
        : '-';
    const groups = user.groups || [];
    const groupText = groups.length > 0 ? groups.join(', ') : '없음';
    const isAdmin = groups.includes('admin');
    
    // 상태 표시: enabled 상태를 우선 확인
    let statusClass, statusText;
    if (!user.enabled) {
        statusClass = 'disabled';
        statusText = '🚫 비활성화됨';
    } else if (status === 'CONFIRMED') {
        statusClass = 'confirmed';
        statusText = '✅ 활성';
    } else if (status === 'FORCE_CHANGE_PASSWORD') {
        statusClass = 'pending';
        statusText = '⚠️ 비밀번호 변경 필요';
    } else if (status === 'RESET_REQUIRED') {
        statusClass = 'pending';
        statusText = '⚠️ 비밀번호 재설정 필요';
    } else {
        statusClass = 'disabled';
        statusText = status;
    }
    
    row.innerHTML = `
        <td><strong>${username}</strong></td>
        <td>${email}</td>
        <td>
            <span class="status-badge ${isAdmin ? 'confirmed' : ''}">${isAdmin ? '👑 ' : ''}${groupText}</span>
        </td>
        <td><span class="status-badge ${statusClass}">${statusText}</span></td>
        <td>${lastLogin}</td>
        <td>
            <div class="action-dropdown">
                <button class="action-btn-icon" onclick="toggleDropdown(event, '${username}')">⋮</button>
                <div class="dropdown-menu" id="dropdown-${username}">
                    ${!isAdmin ? `<a onclick="promoteToAdmin('${username}')">👑 관리자 승격</a>` : ''}
                    <a onclick="showPasswordModal('${username}')">🔑 비밀번호 직접 설정</a>
                    <a onclick="resetPassword('${username}')">📧 비밀번호 재설정 (이메일)</a>
                    <a onclick="toggleUserStatus('${username}', ${user.enabled})">${user.enabled ? '🚫 비활성화' : '✅ 활성화'}</a>
                    <a onclick="deleteUser('${username}')" class="danger">🗑️ 삭제</a>
                </div>
            </div>
        </td>
    `;
    
    return row;
}

function toggleDropdown(event, username) {
    event.stopPropagation();
    
    // 다른 드롭다운 닫기
    document.querySelectorAll('.dropdown-menu').forEach(menu => {
        if (menu.id !== `dropdown-${username}`) {
            menu.classList.remove('show');
        }
    });
    
    // 현재 드롭다운 토글
    const dropdown = document.getElementById(`dropdown-${username}`);
    dropdown.classList.toggle('show');
}

// 드롭다운 외부 클릭 시 닫기
document.addEventListener('click', function() {
    document.querySelectorAll('.dropdown-menu').forEach(menu => {
        menu.classList.remove('show');
    });
});

function filterUsers() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    const groupFilter = document.getElementById('groupFilter').value;
    const statusFilter = document.getElementById('statusFilter').value;
    
    const filtered = allUsers.filter(user => {
        const matchSearch = !searchTerm || 
            user.username.toLowerCase().includes(searchTerm) || 
            (user.email && user.email.toLowerCase().includes(searchTerm));
        
        const matchGroup = !groupFilter || 
            (user.groups && user.groups.includes(groupFilter));
        
        const matchStatus = !statusFilter || user.status === statusFilter;
        
        return matchSearch && matchGroup && matchStatus;
    });
    
    displayUsers(filtered);
}

function showAddUserModal() {
    currentEditUser = null;
    document.getElementById('modalTitle').textContent = '사용자 추가';
    document.getElementById('modalUsername').value = '';
    document.getElementById('modalUsername').disabled = false;
    document.getElementById('modalEmail').value = '';
    document.getElementById('modalGroup').value = 'user';
    document.getElementById('userModal').style.display = 'block';
}

function closeUserModal() {
    document.getElementById('userModal').style.display = 'none';
}

function showPasswordModal(username) {
    document.getElementById('passwordUsername').value = username;
    document.getElementById('newPassword').value = '';
    document.getElementById('confirmPassword').value = '';
    document.getElementById('passwordStrength').innerHTML = '';
    document.getElementById('passwordModal').style.display = 'block';
}

function closePasswordModal() {
    document.getElementById('passwordModal').style.display = 'none';
}

function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    const button = input.nextElementSibling;
    
    if (input.type === 'password') {
        input.type = 'text';
        button.textContent = '🙈';
    } else {
        input.type = 'password';
        button.textContent = '👁️';
    }
}

function checkPasswordStrength() {
    const password = document.getElementById('newPassword').value;
    const strengthDiv = document.getElementById('passwordStrength');
    
    if (!password) {
        strengthDiv.innerHTML = '';
        return;
    }
    
    let strength = 0;
    let feedback = [];
    
    if (password.length >= 8) strength++;
    else feedback.push('최소 8자');
    
    if (/[a-z]/.test(password)) strength++;
    else feedback.push('소문자');
    
    if (/[A-Z]/.test(password)) strength++;
    else feedback.push('대문자');
    
    if (/[0-9]/.test(password)) strength++;
    else feedback.push('숫자');
    
    if (/[^a-zA-Z0-9]/.test(password)) strength++;
    else feedback.push('특수문자');
    
    const levels = ['매우 약함', '약함', '보통', '강함', '매우 강함'];
    const colors = ['#ff4444', '#ff8800', '#ffbb00', '#88cc00', '#00cc44'];
    
    strengthDiv.innerHTML = `
        <div class="strength-bar">
            <div class="strength-fill" style="width: ${strength * 20}%; background: ${colors[strength - 1] || '#ccc'}"></div>
        </div>
        <div class="strength-text" style="color: ${colors[strength - 1] || '#999'}">
            ${levels[strength - 1] || '입력 필요'}
            ${feedback.length > 0 ? ` (필요: ${feedback.join(', ')})` : ''}
        </div>
    `;
}

async function handleUserSubmit(event) {
    event.preventDefault();
    
    const submitBtn = event.target.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoading = submitBtn.querySelector('.btn-loading');
    
    try {
        btnText.style.display = 'none';
        btnLoading.style.display = 'inline';
        submitBtn.disabled = true;
        
        const username = document.getElementById('modalUsername').value;
        const email = document.getElementById('modalEmail').value;
        const group = document.getElementById('modalGroup').value;
        
        await fetchAPI(API_CONFIG.endpoints.users, {
            method: 'POST',
            body: JSON.stringify({ username, email, group })
        });
        
        alert('사용자가 성공적으로 추가되었습니다.\n임시 비밀번호가 이메일로 전송되었습니다.');
        closeUserModal();
        loadUsers();
        
    } catch (error) {
        console.error('Failed to create user:', error);
        alert(`사용자 추가 실패: ${error.message}`);
    } finally {
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
        submitBtn.disabled = false;
    }
}

async function handlePasswordSubmit(event) {
    event.preventDefault();
    
    const username = document.getElementById('passwordUsername').value;
    const password = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    
    if (password !== confirmPassword) {
        alert('비밀번호가 일치하지 않습니다.');
        return;
    }
    
    if (password.length < 8) {
        alert('비밀번호는 최소 8자 이상이어야 합니다.');
        return;
    }
    
    const submitBtn = event.target.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoading = submitBtn.querySelector('.btn-loading');
    
    try {
        btnText.style.display = 'none';
        btnLoading.style.display = 'inline';
        submitBtn.disabled = true;
        
        await fetchAPI(`${API_CONFIG.endpoints.users}/${username}/set-password`, {
            method: 'POST',
            body: JSON.stringify({ password })
        });
        
        alert(`${username} 사용자의 비밀번호가 설정되었습니다.\n사용자는 이제 새 비밀번호로 로그인할 수 있습니다.`);
        closePasswordModal();
        loadUsers();
        
    } catch (error) {
        console.error('Failed to set password:', error);
        alert(`비밀번호 설정 실패: ${error.message}`);
    } finally {
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
        submitBtn.disabled = false;
    }
}

async function resetPassword(username) {
    if (!confirm(`${username} 사용자의 비밀번호를 재설정하시겠습니까?\n임시 비밀번호가 이메일로 전송됩니다.`)) {
        return;
    }
    
    try {
        await fetchAPI(`${API_CONFIG.endpoints.users}/${username}/reset-password`, {
            method: 'POST'
        });
        
        alert('비밀번호가 재설정되었습니다. 임시 비밀번호가 사용자 이메일로 전송되었습니다.');
        loadUsers();
        
    } catch (error) {
        console.error('Failed to reset password:', error);
        alert(`비밀번호 재설정 실패: ${error.message}`);
    }
}

async function promoteToAdmin(username) {
    if (!confirm(`${username} 사용자를 관리자로 승격하시겠습니까?`)) {
        return;
    }
    
    try {
        await fetchAPI(`${API_CONFIG.endpoints.users}/${username}/group`, {
            method: 'POST',
            body: JSON.stringify({ group: 'admin' })
        });
        
        alert(`${username} 사용자가 관리자로 승격되었습니다.`);
        loadUsers();
        
    } catch (error) {
        console.error('Failed to promote user:', error);
        alert(`관리자 승격 실패: ${error.message}`);
    }
}

async function toggleUserStatus(username, isEnabled) {
    const action = isEnabled ? '비활성화' : '활성화';
    
    if (!confirm(`${username} 사용자를 ${action}하시겠습니까?`)) {
        return;
    }
    
    try {
        await fetchAPI(`${API_CONFIG.endpoints.users}/${username}/status`, {
            method: 'PUT',
            body: JSON.stringify({ enabled: !isEnabled })
        });
        
        alert(`사용자가 ${action}되었습니다.`);
        loadUsers();
        
    } catch (error) {
        console.error(`Failed to ${action} user:`, error);
        alert(`사용자 ${action} 실패: ${error.message}`);
    }
}

async function deleteUser(username) {
    if (!confirm(`${username} 사용자를 삭제하시겠습니까? 이 작업은 되돌릴 수 없습니다.`)) {
        return;
    }
    
    try {
        await fetchAPI(`${API_CONFIG.endpoints.users}/${username}`, {
            method: 'DELETE'
        });
        
        alert('사용자가 삭제되었습니다.');
        loadUsers();
        
    } catch (error) {
        console.error('Failed to delete user:', error);
        alert(`사용자 삭제 실패: ${error.message}`);
    }
}
