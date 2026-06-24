const API_CONFIG = {
    baseUrl: 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod',
    endpoints: {
        schedules: '/schedules',
        listAccounts: '/list-accounts'
    }
};

let allSchedules = [];
let allAccounts = [];
let currentEditId = null;

document.addEventListener('DOMContentLoaded', function() {
    if (!initializeAuth()) return;
    if (!isAdmin()) {
        alert('접근 권한이 없습니다. 관리자만 접근 가능합니다.');
        window.location.href = 'index.html';
        return;
    }
    setupEventListeners();
    loadSchedules();
    loadAccounts();
});

function setupEventListeners() {
    document.getElementById('addScheduleBtn').addEventListener('click', showAddModal);
    document.getElementById('scheduleForm').addEventListener('submit', handleSubmit);
    document.getElementById('searchInput').addEventListener('input', filterSchedules);
    document.getElementById('statusFilter').addEventListener('change', filterSchedules);
    document.querySelectorAll('input[name="scheduleType"]').forEach(r => {
        r.addEventListener('change', function() {
            document.getElementById('weeklyOptions').style.display = this.value === 'weekly' ? 'block' : 'none';
            document.getElementById('monthlyOptions').style.display = this.value === 'monthly' ? 'block' : 'none';
        });
    });
    window.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) e.target.style.display = 'none';
        document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('show'));
    });
}

function fetchAPI(url, options = {}) {
    const token = getIdToken();
    if (!token) throw new Error('No auth token');
    return fetch(API_CONFIG.baseUrl + url, {
        ...options,
        headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', ...options.headers }
    }).then(r => { if (!r.ok) return r.json().then(e => { throw new Error(e.error || r.statusText); }); return r.json(); });
}

async function loadSchedules() {
    const tbody = document.getElementById('schedulesTableBody');
    tbody.innerHTML = '<tr><td colspan="8" class="loading">스케줄 목록을 불러오는 중...</td></tr>';
    try {
        allSchedules = await fetchAPI(API_CONFIG.endpoints.schedules);
        displaySchedules(allSchedules);
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="8" class="error">로드 실패: ' + e.message + '</td></tr>';
    }
}

function displaySchedules(list) {
    const tbody = document.getElementById('schedulesTableBody');
    if (!list || list.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="no-data">등록된 스케줄이 없습니다.</td></tr>';
        return;
    }
    tbody.innerHTML = '';
    list.forEach(s => {
        const enabled = s.enabled !== false;
        const statusClass = enabled ? 'confirmed' : 'disabled';
        const statusText = enabled ? '✅ 활성' : '⏸ 비활성';
        const resultClass = s.lastExecutionResult === 'COMPLETED' ? 'completed' : s.lastExecutionResult === 'FAILED' ? 'failed' : s.lastExecutionResult === 'RUNNING' ? 'running' : '';
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${s.accountId}</strong></td>
            <td>${s.customerName || '-'}</td>
            <td>Saltware SCR</td>
            <td>${s.cronDisplayText || s.cronExpression || '-'}</td>
            <td><span class="status-badge ${statusClass}">${statusText}</span></td>
            <td>${s.lastExecutionTime || '-'}</td>
            <td><span class="status-badge ${resultClass}">${s.lastExecutionResult || '-'}</span></td>
            <td>
                <div class="action-dropdown">
                    <button class="action-btn-icon" onclick="toggleDropdown(event,'${s.scheduleId}')">⋮</button>
                    <div class="dropdown-menu" id="dropdown-${s.scheduleId}">
                        <a onclick="runNow('${s.scheduleId}')">▶️ 즉시 실행</a>
                        <a onclick="showEditModal('${s.scheduleId}')">✏️ 수정</a>
                        <a onclick="toggleStatus('${s.scheduleId}',${enabled})">${enabled ? '⏸ 비활성화' : '▶ 활성화'}</a>
                        <a onclick="deleteSchedule('${s.scheduleId}')" class="danger">🗑️ 삭제</a>
                    </div>
                </div>
            </td>`;
        tbody.appendChild(row);
    });
}

function filterSchedules() {
    const search = document.getElementById('searchInput').value.toLowerCase();
    const status = document.getElementById('statusFilter').value;
    const filtered = allSchedules.filter(s => {
        const matchSearch = !search || s.accountId.includes(search) || (s.customerName || '').toLowerCase().includes(search);
        const matchStatus = !status || (status === 'enabled' && s.enabled !== false) || (status === 'disabled' && s.enabled === false);
        return matchSearch && matchStatus;
    });
    displaySchedules(filtered);
}

function toggleDropdown(event, id) {
    event.stopPropagation();
    document.querySelectorAll('.dropdown-menu').forEach(m => { if (m.id !== 'dropdown-' + id) m.classList.remove('show'); });
    document.getElementById('dropdown-' + id).classList.toggle('show');
}

function showAddModal() {
    currentEditId = null;
    document.getElementById('modalTitle').textContent = '스케줄 추가';
    document.getElementById('scheduleForm').reset();
    document.getElementById('weeklyOptions').style.display = 'none';
    document.getElementById('monthlyOptions').style.display = 'none';
    document.getElementById('modalRoleName').value = 'SaltwareCrossAccount';
    document.getElementById('modalExternalId').value = 'REDACTED_EXTERNAL_ID';
    document.getElementById('scheduleModal').style.display = 'block';
}

function showEditModal(id) {
    const s = allSchedules.find(x => x.scheduleId === id);
    if (!s) return;
    currentEditId = id;
    document.getElementById('modalTitle').textContent = '스케줄 수정';
    document.getElementById('modalAccountCombobox').value = s.accountId;
    document.getElementById('modalAccountId').value = s.accountId;
    document.getElementById('modalCustomerName').value = s.customerName || '';
    document.getElementById('modalRoleName').value = s.roleName || 'SaltwareCrossAccount';
    document.getElementById('modalExternalId').value = s.externalId || 'REDACTED_EXTERNAL_ID';
    document.getElementById('scheduleModal').style.display = 'block';
}

function closeModal() { document.getElementById('scheduleModal').style.display = 'none'; }

function buildCronExpression() {
    const type = document.querySelector('input[name="scheduleType"]:checked').value;
    const hour = document.getElementById('scheduleHour').value;
    const minute = document.getElementById('scheduleMinute').value;
    if (type === 'daily') return { expr: `cron(${minute} ${hour} * * ? *)`, display: `매일 ${hour.padStart(2,'0')}:${minute.padStart(2,'0')}` };
    if (type === 'weekly') {
        const days = Array.from(document.querySelectorAll('input[name="weekDay"]:checked')).map(c => c.value);
        if (days.length === 0) { alert('요일을 선택해주세요.'); return null; }
        const dayMap = {MON:'월',TUE:'화',WED:'수',THU:'목',FRI:'금',SAT:'토',SUN:'일'};
        return { expr: `cron(${minute} ${hour} ? * ${days.join(',')} *)`, display: `매주 ${days.map(d=>dayMap[d]).join(',')} ${hour.padStart(2,'0')}:${minute.padStart(2,'0')}` };
    }
    if (type === 'monthly') {
        const day = document.getElementById('monthDay').value;
        return { expr: `cron(${minute} ${hour} ${day} * ? *)`, display: `매월 ${day}일 ${hour.padStart(2,'0')}:${minute.padStart(2,'0')}` };
    }
}

async function handleSubmit(e) {
    e.preventDefault();
    const cron = buildCronExpression();
    if (!cron) return;
    const accountId = document.getElementById('modalAccountCombobox').value.trim();
    if (!accountId || !/^\d{12}$/.test(accountId)) { alert('유효한 12자리 계정 ID를 입력해주세요.'); return; }
    const body = {
        accountId: accountId,
        customerName: document.getElementById('modalCustomerName').value,
        cronExpression: cron.expr,
        cronDisplayText: cron.display,
        roleName: document.getElementById('modalRoleName').value,
        externalId: document.getElementById('modalExternalId').value,
        isExternal: false
    };
    try {
        if (currentEditId) {
            await fetchAPI(API_CONFIG.endpoints.schedules + '/' + currentEditId, { method: 'PUT', body: JSON.stringify(body) });
            alert('스케줄이 수정되었습니다.');
        } else {
            await fetchAPI(API_CONFIG.endpoints.schedules, { method: 'POST', body: JSON.stringify(body) });
            alert('스케줄이 추가되었습니다.');
        }
        closeModal();
        loadSchedules();
    } catch (err) { alert('실패: ' + err.message); }
}

async function deleteSchedule(id) {
    if (!confirm('스케줄을 삭제하시겠습니까?')) return;
    try {
        await fetchAPI(API_CONFIG.endpoints.schedules + '/' + id, { method: 'DELETE' });
        alert('삭제되었습니다.');
        loadSchedules();
    } catch (err) { alert('삭제 실패: ' + err.message); }
}

async function toggleStatus(id, enabled) {
    try {
        await fetchAPI(API_CONFIG.endpoints.schedules + '/' + id, { method: 'PUT', body: JSON.stringify({ enabled: !enabled }) });
        loadSchedules();
    } catch (err) { alert('상태 변경 실패: ' + err.message); }
}

async function runNow(id) {
    if (!confirm('즉시 실행하시겠습니까?')) return;
    try {
        await fetchAPI(API_CONFIG.endpoints.schedules + '/' + id + '/run', { method: 'POST' });
        alert('스캔이 시작되었습니다.');
        loadSchedules();
    } catch (err) { alert('실행 실패: ' + err.message); }
}


// 계정 목록 로딩
async function loadAccounts() {
    try {
        allAccounts = await fetchAPI(API_CONFIG.endpoints.listAccounts);
        console.log(`[schedule] ${allAccounts.length}개 계정 로드 완료`);
    } catch (e) {
        console.error('[schedule] 계정 목록 로드 실패:', e);
        allAccounts = [];
    }
}

// 모달 계정 combobox 이벤트
(function() {
    document.addEventListener('click', function(e) {
        const dd = document.getElementById('modalAccountDropdown');
        if (dd && !e.target.closest('.combobox-container')) dd.style.display = 'none';
    });

    const input = document.getElementById('modalAccountCombobox');
    if (!input) return;

    // 드롭다운 컨테이너 생성
    const container = input.closest('.combobox-container');
    let dd = document.getElementById('modalAccountDropdown');
    if (!dd) {
        dd = document.createElement('div');
        dd.id = 'modalAccountDropdown';
        dd.className = 'combobox-dropdown';
        dd.style.display = 'none';
        container.appendChild(dd);
    }

    input.addEventListener('focus', function() { showAccountDropdown(''); });
    input.addEventListener('input', function() { showAccountDropdown(this.value); });

    const toggle = container.querySelector('.combobox-toggle');
    if (toggle) {
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            dd.style.display = dd.style.display === 'none' ? 'block' : 'none';
            if (dd.style.display === 'block') showAccountDropdown('');
        });
    }
})();

function showAccountDropdown(filter) {
    const dd = document.getElementById('modalAccountDropdown');
    if (!dd) return;
    const lower = filter.toLowerCase();
    const filtered = allAccounts.filter(a => {
        const id = a.Id || a.id || a.accountId || '';
        const name = a.Name || a.name || '';
        const email = a.Email || a.email || '';
        return !lower || id.includes(lower) || name.toLowerCase().includes(lower) || email.toLowerCase().includes(lower);
    });

    if (filtered.length === 0) {
        dd.innerHTML = '<div class="dropdown-no-results">검색 결과 없음</div>';
    } else {
        dd.innerHTML = filtered.map(a => {
            const id = a.Id || a.id || a.accountId || '';
            const name = a.Name || a.name || '';
            return `<div class="dropdown-item" data-id="${id}" data-name="${name}">${id} - ${name}</div>`;
        }).join('');
    }
    dd.style.display = 'block';

    dd.querySelectorAll('.dropdown-item').forEach(item => {
        item.addEventListener('click', function() {
            document.getElementById('modalAccountCombobox').value = this.dataset.id;
            document.getElementById('modalAccountId').value = this.dataset.id;
            if (!document.getElementById('modalCustomerName').value) {
                document.getElementById('modalCustomerName').value = this.dataset.name;
            }
            dd.style.display = 'none';
        });
    });
}
