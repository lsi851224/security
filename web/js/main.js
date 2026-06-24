// API 엔드포인트 설정
const API_CONFIG = {
    baseUrl: 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod',
    endpoints: {
        listAccounts: '/list-accounts',
        startAudit: '/start-audit',
        startAuditFargate: '/start-audit-fargate',
        checkStatus: '/check-status',
        getResults: '/get-results',
        myJobs: '/my-jobs',
        terminateScan: '/terminate-scan',
        deleteJob: '/delete-job'
    }
};

// 전역 변수
let currentJobId = null;
let statusCheckInterval = null;
let statusCheckFailCount = 0;
let auditHistory = [];
let currentView = 'my-jobs';  // 'my-jobs' or 'all-jobs'
let currentUsername = null;
let userIsAdmin = false;

/**
 * 프레임워크 이름 매핑
 */
function getFrameworkDisplayName(frameworkId) {
    const frameworkMap = {
        'kisa_isms_p_2023_korean_aws': 'KISA ISMS-P 2023',
        'kisa_isms_p_2023_korean_aws_custom': 'Saltware SCR 프레임워크 (KISA ISMS-P 2023)',
        'kisa_isms_p_2023_aws': 'KISA ISMS-P 2023',
        'cis_2.0_aws': 'CIS AWS Foundations Benchmark v2.0',
        'cis_3.0_aws': 'CIS AWS Foundations Benchmark v3.0',
        'cis_4.0_aws': 'CIS AWS Foundations Benchmark v4.0',
        'cis_5.0_aws': 'CIS AWS Foundations Benchmark v5.0',
        'pci_4.0_aws': 'PCI DSS v4.0',
        'pci_3.2.1_aws': 'PCI DSS v3.2.1',
        'hipaa_aws': 'HIPAA',
        'iso27001_2022_aws': 'ISO 27001:2022',
        'iso27001_2013_aws': 'ISO 27001:2013',
        'nist_800_53_revision_5_aws': 'NIST 800-53 Revision 5',
        'nist_800_53_revision_4_aws': 'NIST 800-53 Revision 4',
        'nist_800_171_revision_2_aws': 'NIST 800-171 Revision 2',
        'nist_csf_2.0_aws': 'NIST CSF v2.0',
        'nist_csf_1.1_aws': 'NIST CSF v1.1',
        'soc2_aws': 'SOC 2',
        'gdpr_aws': 'GDPR',
        'aws_foundational_security_best_practices_aws': 'AWS Foundational Security Best Practices',
        'aws_well_architected_framework_security_pillar_aws': 'AWS Well-Architected Framework - Security Pillar'
    };
    
    return frameworkMap[frameworkId] || frameworkId;
}

/**
 * 사용자별 localStorage 키 생성
 */
function getUserStorageKey(key) {
    const username = getAuditUsername();
    return `${key}_${username}`;
}

/**
 * 페이지 초기화
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('[INIT] 페이지 초기화 시작');
    
    // 인증 확인 및 초기화
    console.log('[INIT] 인증 확인 시작');
    if (!initializeAuth()) {
        console.log('[INIT] 인증 실패, 로그인 페이지로 이동');
        return;
    }
    console.log('[INIT] 인증 확인 완료');
    
    // 점검 시작 버튼 즉시 활성화
    const startBtn = document.getElementById('startAuditBtn');
    if (startBtn) {
        startBtn.disabled = false;
        const btnText = startBtn.querySelector('.btn-text');
        const btnLoading = startBtn.querySelector('.btn-loading');
        if (btnText && btnLoading) {
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';
        }
        console.log('[INIT] 점검 시작 버튼 활성화');
    }
    
    // 관리자 링크 표시 여부
    const adminLink = document.querySelector('.admin-link');
    userIsAdmin = isAdmin();
    currentUsername = getAuditUsername();
    const userGroups = getUserGroups();
    
    console.log('[INIT] 사용자명:', currentUsername);
    console.log('[INIT] 사용자 그룹:', userGroups);
    console.log('[INIT] 관리자 여부:', userIsAdmin);
    
    if (adminLink) {
        if (!userIsAdmin) {
            console.log('[INIT] 관리자 링크 숨김');
            adminLink.style.display = 'none';
        } else {
            console.log('[INIT] 관리자 링크 표시');
            adminLink.style.display = 'inline-block';
        }
    }
    
    // 이벤트 리스너 설정
    console.log('[INIT] 이벤트 리스너 설정');
    setupEventListeners();
    
    // 계정 목록 로드 (비동기로 처리하여 오류가 있어도 다른 초기화는 계속)
    console.log('[INIT] 계정 목록 로드 시작');
    loadAccounts().catch(error => {
        console.error('[INIT] 계정 목록 로드 실패:', error);
    });
    
    // 진행 중인 점검 복원 및 감지
    console.log('[INIT] 진행 중인 점검 복원');
    restoreOngoingAudit();
    
    // 최근 점검 상태 자동 감지
    console.log('[INIT] 최근 점검 상태 감지');
    checkForRecentAudits();
    
    // 히스토리 로드
    console.log('[INIT] 히스토리 로드');
    loadAuditHistory();
    
    console.log('[INIT] 페이지 초기화 완료');
});

/**
 * 이벤트 리스너 설정
 */
function setupEventListeners() {
    // 계정 새로고침 버튼
    document.getElementById('refreshAccounts').addEventListener('click', loadAccounts);
    
    // 콤보박스 이벤트
    setupComboboxEvents();
    
    // 점검 시작 폼
    document.getElementById('auditForm').addEventListener('submit', startAudit);
    
    // 외부 계정 체크박스 이벤트
    const isExternalCheckbox = document.getElementById('isExternalAccount');
    if (isExternalCheckbox) {
        isExternalCheckbox.addEventListener('change', function(e) {
            const isChecked = e.target.checked;
            const externalGuide = document.getElementById('externalAccountGuide');
            const accountCombobox = document.getElementById('accountCombobox');
            const accountSelect = document.getElementById('accountSelect');
            const customerNameInput = document.getElementById('customerName');
            
            if (isChecked) {
                // 외부 계정 모드
                externalGuide.style.display = 'block';
                accountCombobox.disabled = true;
                accountCombobox.value = '';
                accountSelect.value = '';
                accountSelect.required = false;
                customerNameInput.disabled = true;  // 비활성화 추가
                customerNameInput.value = '';  // 값 초기화
                customerNameInput.required = false;
                document.getElementById('externalAccountId').focus();
            } else {
                // 조직 계정 모드
                externalGuide.style.display = 'none';
                accountCombobox.disabled = false;
                accountSelect.required = true;
                customerNameInput.disabled = false;  // 활성화
                customerNameInput.required = true;
                document.getElementById('externalAccountId').value = '';
                document.getElementById('externalAccountName').value = '';
            }
        });
    }
    
    // CloudFormation 템플릿 다운로드 버튼
    const downloadCfnBtn = document.getElementById('downloadCfnTemplate');
    if (downloadCfnBtn) {
        downloadCfnBtn.addEventListener('click', downloadCloudFormationTemplate);
    }
    
    // 외부 계정 ID 입력 검증 (숫자만)
    const externalAccountIdInput = document.getElementById('externalAccountId');
    if (externalAccountIdInput) {
        externalAccountIdInput.addEventListener('input', function(e) {
            e.target.value = e.target.value.replace(/[^0-9]/g, '');
        });
    }
    
    // 상태 새로고침 버튼
    document.getElementById('refreshStatus').addEventListener('click', checkAuditStatus);
    
    // 스캔 중단 버튼
    const terminateBtn = document.getElementById('terminateScan');
    if (terminateBtn) {
        terminateBtn.addEventListener('click', () => terminateScan());
    }
    
    // 히스토리 뷰 전환 버튼
    const myJobsBtn = document.getElementById('myJobsBtn');
    const allJobsBtn = document.getElementById('allJobsBtn');
    if (myJobsBtn) {
        myJobsBtn.addEventListener('click', () => toggleJobView('my-jobs'));
    }
    if (allJobsBtn) {
        // 관리자가 아니면 전체 작업 버튼 숨김
        if (!isAdmin()) {
            allJobsBtn.style.display = 'none';
        } else {
            allJobsBtn.addEventListener('click', () => toggleJobView('all-jobs'));
        }
    }
    
    // 날짜 필터 변경
    const daysFilter = document.getElementById('daysFilter');
    if (daysFilter) {
        daysFilter.addEventListener('change', () => loadAuditHistory());
    }
}

/**
 * 계정 목록 로드
 */
async function loadAccounts() {
    const refreshBtn = document.getElementById('refreshAccounts');
    const dropdown = document.getElementById('comboboxDropdown');
    
    console.log('[loadAccounts] 계정 목록 로딩 시작');
    
    // UI 상태 즉시 설정
    if (refreshBtn) {
        refreshBtn.textContent = '로딩...';
        refreshBtn.disabled = true;
    }
    
    try {
        // 로딩 상태 표시
        if (dropdown && dropdown.style.display !== 'none') {
            dropdown.innerHTML = '<div class="dropdown-loading">계정 목록을 불러오는 중...</div>';
        }
        
        // API에서 계정 목록 가져오기
        console.log('[loadAccounts] API 호출 시작');
        const accounts = await fetchWithAuth(API_CONFIG.endpoints.listAccounts);
        console.log('[loadAccounts] API 응답 받음:', accounts);
        
        // 전역 변수에 저장
        allAccounts = accounts;
        
        // 입력 필드 초기화
        const accountCombobox = document.getElementById('accountCombobox');
        const accountSelect = document.getElementById('accountSelect');
        if (accountCombobox) accountCombobox.value = '';
        if (accountSelect) accountSelect.value = '';
        
        // 드롭다운 숨기기
        hideDropdown();
        
        console.log(`[loadAccounts] ${accounts.length}개 계정 로드 완료`);
        showNotification(`${accounts.length}개 계정을 불러왔습니다.`, 'success');
        
    } catch (error) {
        console.error('[loadAccounts] 계정 목록 로드 실패:', error);
        showNotification(`계정 목록 로드 실패: ${error.message}`, 'error');
        
        // 오류 시 빈 배열로 설정
        allAccounts = [];
        
    } finally {
        if (refreshBtn) {
            refreshBtn.textContent = '새로고침';
            refreshBtn.disabled = false;
        }
    }
}

// 전역 변수로 전체 계정 목록 저장
let allAccounts = [];
let filteredAccounts = [];
let selectedAccountIndex = -1;

/**
 * 콤보박스 이벤트 설정
 */
function setupComboboxEvents() {
    const input = document.getElementById('accountCombobox');
    const toggle = document.getElementById('comboboxToggle');
    const dropdown = document.getElementById('comboboxDropdown');
    
    // 입력 이벤트
    input.addEventListener('input', function() {
        filterAndShowDropdown(this.value);
    });
    
    // 포커스 이벤트
    input.addEventListener('focus', function() {
        showDropdown();
    });
    
    // 토글 버튼
    toggle.addEventListener('click', function() {
        if (dropdown.style.display === 'none') {
            showDropdown();
            input.focus();
        } else {
            hideDropdown();
        }
    });
    
    // 키보드 이벤트
    input.addEventListener('keydown', function(e) {
        handleKeyboardNavigation(e);
    });
    
    // 외부 클릭 시 드롭다운 숨기기
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.combobox-container')) {
            hideDropdown();
        }
    });
}

/**
 * 드롭다운 표시
 */
function showDropdown() {
    const dropdown = document.getElementById('comboboxDropdown');
    dropdown.style.display = 'block';
    
    if (allAccounts.length === 0) {
        dropdown.innerHTML = '<div class="dropdown-loading">계정 목록을 불러오는 중...</div>';
    } else {
        filterAndShowDropdown(document.getElementById('accountCombobox').value);
    }
}

/**
 * 드롭다운 숨기기
 */
function hideDropdown() {
    document.getElementById('comboboxDropdown').style.display = 'none';
    selectedAccountIndex = -1;
}

/**
 * 필터링 및 드롭다운 업데이트
 */
function filterAndShowDropdown(searchTerm) {
    const dropdown = document.getElementById('comboboxDropdown');
    
    // 검색어로 필터링
    if (!searchTerm.trim()) {
        filteredAccounts = allAccounts;
    } else {
        const term = searchTerm.toLowerCase();
        filteredAccounts = allAccounts.filter(account => 
            account.id.toLowerCase().includes(term) ||
            account.name.toLowerCase().includes(term) ||
            account.email.toLowerCase().includes(term)
        );
    }
    
    // 드롭다운 내용 업데이트
    if (filteredAccounts.length === 0) {
        dropdown.innerHTML = '<div class="dropdown-no-results">검색 결과가 없습니다.</div>';
    } else {
        dropdown.innerHTML = filteredAccounts.map((account, index) => 
            `<div class="dropdown-item" data-index="${index}" data-value="${account.id}">
                <strong>${account.name}</strong> (${account.id})<br>
                <small>${account.email}</small>
            </div>`
        ).join('');
        
        // 클릭 이벤트 추가
        dropdown.querySelectorAll('.dropdown-item').forEach(item => {
            item.addEventListener('click', function() {
                selectAccount(parseInt(this.dataset.index));
            });
        });
    }
    
    selectedAccountIndex = -1;
}

/**
 * 계정 선택
 */
function selectAccount(index) {
    if (index >= 0 && index < filteredAccounts.length) {
        const account = filteredAccounts[index];
        const input = document.getElementById('accountCombobox');
        const hiddenInput = document.getElementById('accountSelect');
        
        input.value = `${account.name} (${account.id})`;
        hiddenInput.value = account.id;
        
        hideDropdown();
    }
}

/**
 * 키보드 네비게이션
 */
function handleKeyboardNavigation(e) {
    const dropdown = document.getElementById('comboboxDropdown');
    
    if (dropdown.style.display === 'none') return;
    
    switch (e.key) {
        case 'ArrowDown':
            e.preventDefault();
            selectedAccountIndex = Math.min(selectedAccountIndex + 1, filteredAccounts.length - 1);
            updateSelection();
            break;
            
        case 'ArrowUp':
            e.preventDefault();
            selectedAccountIndex = Math.max(selectedAccountIndex - 1, -1);
            updateSelection();
            break;
            
        case 'Enter':
            e.preventDefault();
            if (selectedAccountIndex >= 0) {
                selectAccount(selectedAccountIndex);
            }
            break;
            
        case 'Escape':
            hideDropdown();
            break;
    }
}

/**
 * 선택 상태 업데이트
 */
function updateSelection() {
    const items = document.querySelectorAll('.dropdown-item');
    items.forEach((item, index) => {
        item.classList.toggle('selected', index === selectedAccountIndex);
    });
    
    // 선택된 항목으로 스크롤
    if (selectedAccountIndex >= 0) {
        items[selectedAccountIndex].scrollIntoView({ block: 'nearest' });
    }
}

/**
 * 점검용 사용자명 가져오기 (로그인된 사용자 기반)
 */
function getAuditUsername() {
    // auth.js의 getCurrentUsername() 함수 사용
    const authGetCurrentUsername = window.getCurrentUsername;
    const loggedInUsername = authGetCurrentUsername ? authGetCurrentUsername() : null;
    
    if (loggedInUsername) {
        // 특수문자 제거 및 길이 제한
        return loggedInUsername.replace(/[^a-zA-Z0-9가-힣_-]/g, '').substring(0, 20);
    }
    
    // fallback: 로그인 정보가 없으면 기본값
    return 'user';
}

/**
 * 역할 설정 패널 토글
 */
function toggleRoleConfig() {
    const panel = document.getElementById('roleConfigPanel');
    const arrow = document.getElementById('roleConfigArrow');
    if (panel.style.display === 'none') {
        panel.style.display = 'block';
        arrow.textContent = '▼';
    } else {
        panel.style.display = 'none';
        arrow.textContent = '▶';
    }
}

/**
 * 점검 시작
 */
async function startAudit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    
    // 외부 계정 체크 여부 확인
    const isExternal = document.getElementById('isExternalAccount').checked;
    
    let accountId, customerName;
    
    if (isExternal) {
        // 외부 계정 모드
        accountId = document.getElementById('externalAccountId').value.trim();
        customerName = document.getElementById('externalAccountName').value.trim() || `외부계정-${accountId}`;
        
        // 외부 계정 검증
        if (!accountId) {
            showNotification('외부 계정 ID를 입력해주세요.', 'error');
            return;
        }
        if (!/^\d{12}$/.test(accountId)) {
            showNotification('계정 ID는 12자리 숫자여야 합니다.', 'error');
            return;
        }
    } else {
        // 조직 계정 모드
        accountId = document.getElementById('accountSelect').value;
        customerName = document.getElementById('customerName').value.trim();
        
        if (!accountId) {
            showNotification('계정을 선택해주세요.', 'error');
            return;
        }
    }
    
    const auditConfig = {
        accountId: accountId,
        framework: document.getElementById('frameworkSelect').value,
        customerName: customerName,
        isExternal: isExternal,
        outputFormat: 'html json-ocsf csv',
        roleName: document.getElementById('roleName')?.value?.trim() || 'SaltwareCrossAccount',
        externalId: document.getElementById('externalId')?.value?.trim() || 'REDACTED_EXTERNAL_ID'
    };
    
    // 유효성 검사
    if (!auditConfig.framework || !auditConfig.customerName) {
        showNotification('모든 필드를 입력해주세요.', 'error');
        return;
    }
    
    // Role 이름 패턴 검증
    if (!/^[a-zA-Z0-9+=,.@_-]+$/.test(auditConfig.roleName) || auditConfig.roleName.length > 64) {
        showNotification('Role 이름은 영문, 숫자, +=,.@_- 문자만 허용되며 최대 64자입니다.', 'error');
        return;
    }
    
    // 기본값 변경 시 확인
    if (auditConfig.roleName !== 'SaltwareCrossAccount' || auditConfig.externalId !== 'REDACTED_EXTERNAL_ID') {
        if (!confirm(`역할 설정이 기본값과 다릅니다.\n\nRole: ${auditConfig.roleName}\nExternal ID: ${auditConfig.externalId}\n\n대상 계정에 해당 Role이 존재하는지 확인하셨습니까?`)) {
            return;
        }
    }
    
    const startBtn = document.getElementById('startAuditBtn');
    
    try {
        console.log('[startAudit] 점검 시작 - 설정:', auditConfig);
        
        // 이전 점검 데이터 클리어
        localStorage.removeItem(getUserStorageKey('ongoingAudit'));
        currentJobId = null;
        
        // 기존 상태 모니터링 중지
        if (statusCheckInterval) {
            clearInterval(statusCheckInterval);
            statusCheckInterval = null;
        }
        
        // 이전 결과 섹션 숨기기
        document.getElementById('resultsSection').style.display = 'none';
        document.getElementById('downloadLinks').innerHTML = '';
        
        // 로딩 상태
        startBtn.querySelector('.btn-text').style.display = 'none';
        startBtn.querySelector('.btn-loading').style.display = 'inline';
        startBtn.disabled = true;
        
        // Fargate 엔드포인트 사용 (기본값)
        const endpoint = API_CONFIG.endpoints.startAuditFargate;
        
        // API 호출
        console.log('[startAudit] API 호출 시작 - 엔드포인트:', endpoint);
        const response = await fetchWithAuth(endpoint, {
            method: 'POST',
            body: JSON.stringify(auditConfig)
        });
        
        console.log('[startAudit] API 응답:', response);
        
        if (!response.jobId) {
            throw new Error('점검 시작 응답에 Job ID가 없습니다.');
        }
        
        currentJobId = response.jobId;
        console.log('[startAudit] Job ID 설정:', currentJobId);
        
        // 최근 점검 목록에 추가
        addToRecentJobs({
            jobId: currentJobId,
            accountId: auditConfig.accountId,
            framework: auditConfig.framework,
            outputFormat: auditConfig.outputFormat,
            startTime: new Date().toISOString()
        });
        
        // 로컬 스토리지에 새로운 진행 중인 점검 정보 저장
        localStorage.setItem(getUserStorageKey('ongoingAudit'), JSON.stringify({
            jobId: currentJobId,
            accountId: auditConfig.accountId,
            framework: auditConfig.framework,
            outputFormat: auditConfig.outputFormat,
            customerName: auditConfig.customerName,
            isExternal: auditConfig.isExternal || false,
            roleName: auditConfig.roleName,
            externalId: auditConfig.externalId,
            startTime: new Date().toISOString()
        }));
        
        // 상태 섹션 표시 (새로운 데이터로)
        showStatusSection(auditConfig);
        
        // 상태 모니터링 시작
        console.log('[startAudit] 상태 모니터링 시작');
        startStatusMonitoring();
        
        showNotification('점검이 시작되었습니다.', 'success');
        
    } catch (error) {
        console.error('[startAudit] 점검 시작 실패:', error);
        console.error('Error details:', {
            message: error.message,
            stack: error.stack,
            auditConfig: auditConfig
        });
        showNotification(`점검 시작에 실패했습니다: ${error.message}`, 'error');
    } finally {
        // 로딩 상태 해제
        startBtn.querySelector('.btn-text').style.display = 'inline';
        startBtn.querySelector('.btn-loading').style.display = 'none';
        startBtn.disabled = false;
    }
}

/**
 * 상태 섹션 표시
 */
function showStatusSection(auditConfig) {
    const statusSection = document.getElementById('statusSection');
    const isExternal = auditConfig.isExternal || false;
    
    let selectedAccountText;
    if (isExternal) {
        selectedAccountText = `${auditConfig.customerName} (${auditConfig.accountId}) [외부 계정]`;
    } else {
        const accountCombobox = document.getElementById('accountCombobox');
        if (accountCombobox && accountCombobox.value) {
            selectedAccountText = accountCombobox.value;
        } else if (auditConfig.customerName) {
            selectedAccountText = `${auditConfig.customerName} (${auditConfig.accountId})`;
        } else {
            const matched = allAccounts.find(a => a.id === auditConfig.accountId);
            selectedAccountText = matched ? `${matched.name} (${matched.id})` : auditConfig.accountId;
        }
    }
    
    // Job 정보 업데이트
    document.getElementById('jobId').textContent = currentJobId;
    document.getElementById('targetAccount').textContent = selectedAccountText;
    document.getElementById('currentStatus').textContent = 'PENDING';
    document.getElementById('currentStatus').className = 'status-badge pending';
    document.getElementById('currentStep').textContent = '점검 준비 중...';
    
    // 프로그레스 바 초기화
    updateProgress(0, '점검 준비 중...');
    
    // 중단 버튼 표시
    const terminateBtn = document.getElementById('terminateScan');
    if (terminateBtn) {
        terminateBtn.style.display = 'inline-block';
    }
    
    // 섹션 표시
    statusSection.style.display = 'block';
    statusSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * 보고서 파일이 생성될 때까지 대기
 */
async function waitForReportFile(jobId, status, maxRetries = 6) {
    console.log('[waitForReportFile] 보고서 파일 대기 시작');
    
    for (let i = 0; i < maxRetries; i++) {
        try {
            console.log(`[waitForReportFile] 시도 ${i + 1}/${maxRetries}`);
            
            const resultResponse = await fetchWithAuth(`${API_CONFIG.endpoints.getResults}/${jobId}`);
            
            // 두 가지 응답 형태 처리: { jobs: [...] } 또는 { jobId, resultFiles, ... }
            let resultFiles = [];
            
            if (resultResponse) {
                if (resultResponse.jobs && resultResponse.jobs.length > 0) {
                    // 히스토리 상세보기 형태
                    resultFiles = resultResponse.jobs[0].resultFiles || [];
                } else if (resultResponse.resultFiles) {
                    // 직접 반환 형태
                    resultFiles = resultResponse.resultFiles;
                }
                
                console.log(`[waitForReportFile] 파일 수: ${resultFiles.length}`);
                
                // 파일이 있으면 바로 표시 (프레임워크에 관계없이)
                if (resultFiles.length > 0) {
                    console.log('[waitForReportFile] 결과 파일 발견!');
                    status.resultFiles = resultFiles;
                    showResultsSection(status);
                    return;
                }
                
                console.log(`[waitForReportFile] 결과 파일 없음, 5초 후 재시도...`);
            }
            
            // 5초 대기
            await new Promise(resolve => setTimeout(resolve, 5000));
            
        } catch (error) {
            console.error(`[waitForReportFile] 시도 ${i + 1} 실패:`, error);
        }
    }
    
    // 최대 재시도 후에도 파일이 없으면 빈 배열로 표시
    console.warn('[waitForReportFile] 결과 파일을 찾을 수 없음');
    status.resultFiles = [];
    showResultsSection(status);
}

/**
 * 상태 모니터링 시작
 */
function startStatusMonitoring() {
    console.log('[startStatusMonitoring] 상태 모니터링 시작');
    
    if (statusCheckInterval) {
        console.log('[startStatusMonitoring] 기존 인터벌 정리');
        clearInterval(statusCheckInterval);
    }
    
    // 실패 카운터 초기화
    statusCheckFailCount = 0;
    
    // 5초마다 상태 확인
    statusCheckInterval = setInterval(checkAuditStatus, 5000);
    console.log('[startStatusMonitoring] 5초 간격 인터벌 설정');
    
    // 즉시 한 번 확인
    console.log('[startStatusMonitoring] 즉시 상태 확인 실행');
    checkAuditStatus();
}

/**
 * 점검 상태 확인
 */
async function checkAuditStatus() {
    if (!currentJobId) {
        console.log('[checkAuditStatus] currentJobId가 없음');
        return;
    }
    
    try {
        console.log('[checkAuditStatus] 상태 확인 시작 - Job ID:', currentJobId);
        const status = await fetchWithAuth(`${API_CONFIG.endpoints.checkStatus}/${currentJobId}`);
        console.log('[checkAuditStatus] 상태 응답:', status);
        
        // 상태 업데이트
        updateStatusDisplay(status);
        
        // 완료된 경우 모니터링 중지 및 결과 표시
        if (status.status === 'COMPLETED') {
            console.log('[checkAuditStatus] 점검 완료');
            stopStatusMonitoring();
            
            // 보고서 파일 대기 (최대 30초, 6회 재시도)
            const jobId = status.jobId || currentJobId;
            console.log('[checkAuditStatus] 보고서 파일 대기 시작... Job ID:', jobId);
            await waitForReportFile(jobId, status);
        } else if (status.status === 'FAILED') {
            console.log('[checkAuditStatus] 점검 실패:', status.errorMessage);
            stopStatusMonitoring();
            showNotification('점검이 실패했습니다: ' + (status.errorMessage || '알 수 없는 오류'), 'error');
        } else if (status.status === 'Terminated' || status.status === 'TERMINATED') {
            console.log('[checkAuditStatus] 점검 중단됨');
            stopStatusMonitoring();
            showNotification('점검이 중단되었습니다.', 'info');
        } else {
            console.log('[checkAuditStatus] 점검 진행 중:', status.status);
        }
        
    } catch (error) {
        console.error('[checkAuditStatus] 상태 확인 실패:', error);
        
        // 연속 실패 카운터 증가
        statusCheckFailCount = (statusCheckFailCount || 0) + 1;
        
        if (statusCheckFailCount >= 3) {
            console.error('[checkAuditStatus] 연속 3회 실패, 모니터링 중지');
            stopStatusMonitoring();
            showNotification('상태 확인에 실패했습니다. 새로고침 후 다시 시도해주세요.', 'error');
        } else {
            console.log(`[checkAuditStatus] 상태 확인 실패 (${statusCheckFailCount}/3), 계속 시도`);
        }
    }
}

/**
 * 상태 표시 업데이트
 */
function updateStatusDisplay(status) {
    // 상태 배지 업데이트
    const statusBadge = document.getElementById('currentStatus');
    statusBadge.textContent = status.status;
    statusBadge.className = `status-badge ${status.status.toLowerCase()}`;
    
    // 현재 단계 업데이트 (message 필드 사용)
    const stepMessage = status.message || status.currentStep || '-';
    document.getElementById('currentStep').textContent = stepMessage;
    
    // 오류 메시지 표시
    const errorElement = document.getElementById('errorMessage');
    if (status.status === 'FAILED' && status.errorMessage) {
        errorElement.textContent = status.errorMessage;
        errorElement.style.display = 'block';
        
        // 재시작 버튼 표시
        showRestartButton();
        
        // 실패 알림 표시
        showNotification(`점검이 실패했습니다: ${status.errorMessage}`, 'error');
    } else {
        errorElement.style.display = 'none';
        
        // 재시작 버튼 숨기기
        const restartBtn = document.getElementById('restartBtn');
        if (restartBtn) {
            restartBtn.style.display = 'none';
        }
    }
    
    // 프로그레스 바 업데이트 (message 필드 사용)
    updateProgress(status.progress || 0, stepMessage);
    
    // 점검 완료 시 로컬 스토리지 정리 및 소요 시간 표시
    if (status.status === 'COMPLETED' || status.status === 'FAILED') {
        localStorage.removeItem(getUserStorageKey('ongoingAudit'));
        stopStatusMonitoring();
        
        // 완료 시 소요 시간 계산 및 표시
        if (status.status === 'COMPLETED') {
            displayCompletionTime(status);
        }
    }
}

/**
 * 완료 시간 및 소요 시간 표시
 */
function displayCompletionTime(status) {
    const currentStep = document.getElementById('currentStep');
    
    // 시작 시간과 완료 시간 계산
    const ongoingAudit = JSON.parse(localStorage.getItem(getUserStorageKey('ongoingAudit')) || '{}');
    const startTime = ongoingAudit.startTime;
    const endTime = status.timestamp || new Date().toISOString();
    
    if (startTime) {
        const start = new Date(startTime);
        const end = new Date(endTime);
        const durationMs = end - start;
        
        // 소요 시간 계산 (분, 초)
        const minutes = Math.floor(durationMs / 60000);
        const seconds = Math.floor((durationMs % 60000) / 1000);
        
        const durationText = minutes > 0 
            ? `${minutes}분 ${seconds}초` 
            : `${seconds}초`;
        
        currentStep.textContent = `✅ 점검 완료 (소요 시간: ${durationText})`;
    } else {
        currentStep.textContent = '✅ 점검 완료';
    }
}

/**
 * 재시작 버튼 표시
 */
function showRestartButton() {
    const restartBtn = document.getElementById('restartBtn');
    if (restartBtn) {
        restartBtn.style.display = 'inline-block';
        restartBtn.onclick = resetAuditForm;
    }
}

/**
 * 점검 폼 초기화
 */
function resetAuditForm() {
    // 현재 작업 정리
    currentJobId = null;
    stopStatusMonitoring();
    
    // UI 초기화
    document.getElementById('statusSection').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
    document.getElementById('restartBtn').style.display = 'none';
    
    // 폼 활성화
    document.getElementById('auditForm').style.display = 'block';
    document.getElementById('startAuditBtn').disabled = false;
    
    // 프로그레스 바 초기화
    updateProgress(0, '');
    
    showNotification('점검 폼이 초기화되었습니다.', 'info');
}

/**
 * 프로그레스 바 업데이트
 */
function updateProgress(percentage, stepText) {
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const currentStep = document.getElementById('currentStep');
    
    progressFill.style.width = `${percentage}%`;
    progressText.textContent = `${percentage}%`;
    
    // 진행 단계 메시지 표시
    if (stepText && currentStep) {
        currentStep.textContent = stepText;
    }
}

/**
 * 상태 모니터링 중지
 */
function stopStatusMonitoring() {
    console.log('[stopStatusMonitoring] 상태 모니터링 중지');
    
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
        statusCheckInterval = null;
        console.log('[stopStatusMonitoring] 인터벌 정리 완료');
    }
    
    // 실패 카운터 초기화
    statusCheckFailCount = 0;
    
    // 현재 Job ID 초기화
    currentJobId = null;
    
    // UI 초기화
    const progressContainer = document.getElementById('progressContainer');
    const startBtn = document.getElementById('startAuditBtn');
    const terminateBtn = document.getElementById('terminateScan');
    
    if (progressContainer) {
        progressContainer.style.display = 'none';
    }
    
    if (terminateBtn) {
        terminateBtn.style.display = 'none';
    }
    
    if (startBtn) {
        startBtn.disabled = false;
        console.log('[stopStatusMonitoring] 점검 시작 버튼 활성화');
    }
}

/**
 * 결과 섹션 표시
 */
function showResultsSection(status) {
    const resultsSection = document.getElementById('resultsSection');
    
    // 완료 시간 계산
    let startTime, endTime, duration;
    
    // startTime이 있으면 사용, 없으면 Job ID에서 추출
    if (status.startTime) {
        startTime = new Date(status.startTime);
    } else if (status.jobId) {
        // Job ID 형식: YYYYMMDD-username-accountid-random
        // 또는 YYYYMMDD-HHMM-username-accountid-random
        const jobIdParts = status.jobId.split('-');
        const dateStr = jobIdParts[0]; // YYYYMMDD
        
        // YYYYMMDD를 Date로 변환
        const year = dateStr.substring(0, 4);
        const month = dateStr.substring(4, 6);
        const day = dateStr.substring(6, 8);
        startTime = new Date(`${year}-${month}-${day}`);
    }
    
    // 완료 시간은 timestamp 또는 현재 시간
    endTime = status.timestamp ? new Date(status.timestamp) : new Date();
    
    // 소요 시간 계산
    if (startTime && !isNaN(startTime.getTime())) {
        duration = Math.round((endTime - startTime) / 1000 / 60); // 분 단위
        if (duration < 1) duration = 1; // 최소 1분
    } else {
        duration = '-';
    }
    
    document.getElementById('completionTime').textContent = endTime.toLocaleString('ko-KR');
    document.getElementById('duration').textContent = duration === '-' ? duration : `${duration}분`;
    
    // 다운로드 링크 생성 (프레임워크 정보 전달)
    generateDownloadLinks(status.resultFiles || [], status.framework);
    
    // 섹션 표시
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
    
    // 히스토리에 추가 (상세보기가 아닌 경우만)
    // 상세보기는 이미 히스토리에 있는 항목을 보는 것이므로 중복 추가 방지
    if (currentJobId === status.jobId) {
        addToHistory(status);
    }
}

/**
 * 다운로드 링크 생성
 */
function generateDownloadLinks(resultFiles, framework) {
    const downloadLinks = document.getElementById('downloadLinks');
    downloadLinks.innerHTML = '';
    
    if (!resultFiles || resultFiles.length === 0) {
        downloadLinks.innerHTML = '<p>다운로드 가능한 파일이 없습니다.</p>';
        return;
    }
    
    let filteredFiles = [];
    
    // Saltware SCR 프레임워크는 report HTML만
    if (framework === 'kisa_isms_p_2023_korean_aws_custom') {
        filteredFiles = resultFiles.filter(file => {
            const fileName = file.fileName || file.split('/').pop();
            return fileName.includes('report') && fileName.endsWith('.html');
        });
    } else {
        // 다른 프레임워크는 Prowler 원본 파일들 (report 제외)
        filteredFiles = resultFiles.filter(file => {
            const fileName = file.fileName || file.split('/').pop();
            return !fileName.includes('prowler-summary') && 
                   !fileName.includes('customer_info') &&
                   !fileName.includes('report-') &&
                   (fileName.endsWith('.html') || fileName.endsWith('.csv') || fileName.endsWith('.json'));
        });
    }
    
    if (filteredFiles.length === 0) {
        downloadLinks.innerHTML = '<p>다운로드 가능한 파일이 없습니다.</p>';
        return;
    }
    
    filteredFiles.forEach(file => {
        const linkDiv = document.createElement('div');
        linkDiv.className = 'download-link';
        
        // file이 객체인 경우 (Lambda 응답)
        const fileName = file.fileName || file.split('/').pop();
        const fileUrl = file.downloadUrl || file.url || file;  // downloadUrl 우선 사용
        const fileSize = file.size ? formatFileSize(file.size) : '-';
        const fileType = fileName.split('.').pop().toUpperCase();
        
        linkDiv.innerHTML = `
            <div>
                <a href="${fileUrl}" target="_blank">${fileName}</a>
                <span class="file-type">${fileType}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="file-size">${fileSize}</span>
                <button onclick="downloadFile('${fileUrl}', '${fileName}')" class="download-btn" title="파일 다운로드">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                        <polyline points="7 10 12 15 17 10"></polyline>
                        <line x1="12" y1="15" x2="12" y2="3"></line>
                    </svg>
                    다운로드
                </button>
            </div>
        `;
        
        downloadLinks.appendChild(linkDiv);
    });
}

/**
 * 파일 다운로드
 */
async function downloadFile(url, fileName) {
    try {
        // S3 presigned URL은 직접 다운로드
        const link = document.createElement('a');
        link.href = url;
        link.download = fileName;
        link.style.display = 'none';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    } catch (error) {
        console.error('Download failed:', error);
        alert('파일 다운로드에 실패했습니다.');
    }
}

/**
 * 파일 크기 포맷팅
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}


/**
 * 진행 중인 점검 복원 (실시간 상태 확인 포함)
 */
async function restoreOngoingAudit() {
    console.log('[restoreOngoingAudit] 진행 중인 점검 복원 시작');
    const ongoingAudit = localStorage.getItem(getUserStorageKey('ongoingAudit'));
    
    if (!ongoingAudit) {
        console.log('[restoreOngoingAudit] 저장된 진행 중인 점검 없음');
        return;
    }
    
    try {
        const auditInfo = JSON.parse(ongoingAudit);
        console.log('[restoreOngoingAudit] 저장된 점검 정보:', auditInfo.jobId);
        
        // 로딩 상태 표시
        const statusSection = document.getElementById('statusSection');
        statusSection.style.display = 'block';
        document.getElementById('jobId').textContent = auditInfo.jobId;
        document.getElementById('currentStep').textContent = '이전 점검 상태 확인 중...';
        document.getElementById('currentStatus').textContent = '확인 중';
        document.getElementById('currentStatus').className = 'status-badge pending';
        updateProgress(0, '상태 확인 중...');
        
        // 점검 상태 실시간 확인
        const status = await fetchWithAuth(`${API_CONFIG.endpoints.checkStatus}/${auditInfo.jobId}`);
        console.log('[restoreOngoingAudit] 점검 상태:', status.status);
        
        // 완료, 실패, 중단된 점검이면 로컬 스토리지에서 제거
        if (status.status === 'COMPLETED' || status.status === 'FAILED' || 
            status.status === 'Terminated' || status.status === 'TERMINATED') {
            console.log('[restoreOngoingAudit] 종료된 점검이므로 제거:', status.status);
            localStorage.removeItem(getUserStorageKey('ongoingAudit'));
            statusSection.style.display = 'none';
            return;
        }
        
        // 실제로 진행 중인 점검만 복원
        if (status.status === 'RUNNING' || status.status === 'PENDING' || status.status === 'STARTING') {
            console.log('[restoreOngoingAudit] 진행 중인 점검 복원:', auditInfo.jobId);
            currentJobId = auditInfo.jobId;
            
            // UI 복원 (API 응답 후)
            showStatusSection({
                accountId: auditInfo.accountId,
                framework: auditInfo.framework,
                outputFormat: auditInfo.outputFormat,
                customerName: auditInfo.customerName,
                isExternal: auditInfo.isExternal
            });
            
            // 실시간 상태로 업데이트
            updateStatusDisplay(status);
            startStatusMonitoring();
            
            showNotification(`진행 중인 점검이 복원되었습니다: ${auditInfo.jobId.substring(0, 20)}...`, 'success');
        } else {
            // 알 수 없는 상태면 로컬 스토리지에서 제거
            console.log('[restoreOngoingAudit] 알 수 없는 상태이므로 제거:', status.status);
            localStorage.removeItem(getUserStorageKey('ongoingAudit'));
            statusSection.style.display = 'none';
        }
        
    } catch (error) {
        console.log('[restoreOngoingAudit] 진행 중인 점검 복원 실패:', error);
        // 오류 발생 시 로컬 스토리지 클리어 및 UI 숨김
        localStorage.removeItem(getUserStorageKey('ongoingAudit'));
        const statusSection = document.getElementById('statusSection');
        if (statusSection) {
            statusSection.style.display = 'none';
        }
    }
}

/**
 * 히스토리에 추가
 */
function addToHistory(status) {
    // jobId가 없으면 추가하지 않음
    const jobId = status.jobId || currentJobId;
    if (!jobId) {
        console.warn('[addToHistory] jobId가 없어서 히스토리에 추가하지 않음');
        return;
    }
    
    // 이미 히스토리에 있는지 확인
    const existingIndex = auditHistory.findIndex(item => item.jobId === jobId);
    
    const historyItem = {
        jobId: jobId,
        accountId: status.accountId,
        framework: status.framework,
        status: status.status,
        startTime: status.startTime,
        endTime: new Date().toISOString()
    };
    
    if (existingIndex >= 0) {
        // 기존 항목 업데이트
        auditHistory[existingIndex] = historyItem;
    } else {
        // 새 항목 추가
        auditHistory.unshift(historyItem);
    }
    
    updateHistoryTable();
}

let currentHistoryPage = 1;
let historyPageSize = 20;

/**
 * 히스토리 테이블 업데이트
 */
function updateHistoryTable() {
    const historyBody = document.getElementById('historyBody');
    historyBody.innerHTML = '';
    
    const currentUsername = getAuditUsername();
    const userIsAdmin = isAdmin();
    
    console.log('[updateHistoryTable] Current user:', currentUsername, 'Is admin:', userIsAdmin);
    
    // 삭제 버튼 표시/숨김
    const deleteBtn = document.getElementById('deleteSelectedBtn');
    if (deleteBtn) {
        deleteBtn.style.display = userIsAdmin ? 'inline-block' : 'none';
    }
    
    // 페이징 계산
    const totalItems = auditHistory.length;
    const totalPages = Math.max(1, Math.ceil(totalItems / historyPageSize));
    if (currentHistoryPage > totalPages) currentHistoryPage = totalPages;
    const startIdx = (currentHistoryPage - 1) * historyPageSize;
    const pageItems = auditHistory.slice(startIdx, startIdx + historyPageSize);
    
    pageItems.forEach(item => {
        const row = document.createElement('tr');
        
        // 전체 작업 보기일 때 사용자명 표시
        const usernameColumn = currentView === 'all-jobs' 
            ? `<td>${item.username || '-'}</td>` 
            : '';
        
        // 체크박스 (관리자만 표시)
        const checkboxColumn = userIsAdmin 
            ? `<td style="text-align: center;"><input type="checkbox" class="job-checkbox" value="${item.jobId}"></td>` 
            : '';
        
        row.innerHTML = `
            ${checkboxColumn}
            <td>${item.jobId}</td>
            <td>${item.accountId}</td>
            <td>${getFrameworkDisplayName(item.framework)}</td>
            ${usernameColumn}
            <td><span class="status-badge ${item.status.toLowerCase()}">${item.status}</span></td>
            <td>${new Date(item.startTime).toLocaleString('ko-KR')}</td>
            <td>
                <button class="action-btn" onclick="viewJobDetails('${item.jobId}')">상세보기</button>
            </td>
        `;
        historyBody.appendChild(row);
    });
    
    // 테이블 헤더도 업데이트
    updateHistoryTableHeader();
    
    // 페이지네이션 렌더링
    renderHistoryPagination(totalPages);
}

/**
 * 히스토리 페이지네이션 렌더링
 */
function renderHistoryPagination(totalPages) {
    let paginationDiv = document.getElementById('historyPagination');
    if (!paginationDiv) {
        paginationDiv = document.createElement('div');
        paginationDiv.id = 'historyPagination';
        paginationDiv.style.cssText = 'display:flex;justify-content:center;align-items:center;gap:4px;margin-top:15px;';
        const historyTable = document.querySelector('.history-table');
        historyTable.parentNode.insertBefore(paginationDiv, historyTable.nextSibling);
    }
    if (totalPages <= 1) { paginationDiv.innerHTML = ''; return; }
    let html = `<select onchange="changeHistoryPageSize(this.value)" style="padding:6px 8px;border:1px solid #ddd;border-radius:4px;background:white;cursor:pointer;font-size:13px;margin-right:8px;">
        <option value="10" ${historyPageSize===10?'selected':''}>10개</option>
        <option value="20" ${historyPageSize===20?'selected':''}>20개</option>
        <option value="50" ${historyPageSize===50?'selected':''}>50개</option>
    </select>`;
    html += `<button onclick="goHistoryPage(${currentHistoryPage - 1})" ${currentHistoryPage === 1 ? 'disabled' : ''} style="padding:6px 10px;border:1px solid #ddd;border-radius:4px;background:white;cursor:pointer;">&lt;</button>`;
    for (let i = 1; i <= totalPages; i++) {
        const active = i === currentHistoryPage;
        html += `<button onclick="goHistoryPage(${i})" style="padding:6px 10px;border:1px solid ${active ? '#3498db' : '#ddd'};border-radius:4px;background:${active ? '#3498db' : 'white'};color:${active ? 'white' : '#333'};cursor:pointer;font-weight:${active ? '600' : 'normal'}">${i}</button>`;
    }
    html += `<button onclick="goHistoryPage(${currentHistoryPage + 1})" ${currentHistoryPage === totalPages ? 'disabled' : ''} style="padding:6px 10px;border:1px solid #ddd;border-radius:4px;background:white;cursor:pointer;">&gt;</button>`;
    paginationDiv.innerHTML = html;
}

function goHistoryPage(page) {
    const totalPages = Math.max(1, Math.ceil(auditHistory.length / historyPageSize));
    if (page < 1 || page > totalPages) return;
    currentHistoryPage = page;
    updateHistoryTable();
}

function changeHistoryPageSize(size) {
    historyPageSize = parseInt(size);
    currentHistoryPage = 1;
    updateHistoryTable();
}

/**
 * 히스토리 테이블 헤더 업데이트
 */
function updateHistoryTableHeader() {
    const historyHead = document.querySelector('#historyTable thead tr');
    if (!historyHead) return;
    
    const userIsAdmin = isAdmin();
    const usernameHeader = currentView === 'all-jobs' 
        ? '<th>사용자</th>' 
        : '';
    
    const checkboxHeader = userIsAdmin 
        ? '<th style="text-align: center;"><input type="checkbox" id="selectAllJobs" onchange="toggleAllCheckboxes(this)"></th>' 
        : '';
    
    historyHead.innerHTML = `
        ${checkboxHeader}
        <th>Job ID</th>
        <th>계정 ID</th>
        <th>프레임워크</th>
        ${usernameHeader}
        <th>상태</th>
        <th>시작 시간</th>
        <th>작업</th>
    `;
}

/**
 * 작업 히스토리 뷰 전환
 */
function toggleJobView(view) {
    console.log(`[toggleJobView] Switching to ${view}`);
    
    // 관리자가 아닌데 전체 작업 보기 시도 시 차단
    if (view === 'all-jobs' && !isAdmin()) {
        alert('전체 작업 조회는 관리자만 가능합니다.');
        return;
    }
    
    currentView = view;
    
    // 버튼 활성화 상태 변경
    const myJobsBtn = document.getElementById('myJobsBtn');
    const allJobsBtn = document.getElementById('allJobsBtn');
    
    if (myJobsBtn && allJobsBtn) {
        myJobsBtn.classList.toggle('active', view === 'my-jobs');
        allJobsBtn.classList.toggle('active', view === 'all-jobs');
    }
    
    // 히스토리 다시 로드
    loadAuditHistory();
}

/**
 * 작업 상세보기 (모달)
 */
async function viewJobDetails(jobId) {
    try {
        console.log('[viewJobDetails] Job 상세보기 (모달):', jobId);
        
        // auditHistory에서 먼저 찾기 (API 호출 없이 즉시)
        let status = auditHistory.find(j => j.jobId === jobId);
        if (!status) {
            // fallback: API 호출
            status = await fetchWithAuth(`${API_CONFIG.endpoints.checkStatus}/${jobId}`);
        }
        console.log('[viewJobDetails] 상태 조회 결과:', status);

        // 모달에 데이터 채우기
        document.getElementById('modalJobId').textContent = jobId;
        document.getElementById('modalAccount').textContent = status.accountId || '-';
        const badge = document.getElementById('modalStatus');
        badge.textContent = status.status || '-';
        badge.className = 'status-badge ' + (status.status || '').toLowerCase();
        document.getElementById('modalFramework').textContent = getFrameworkDisplayName(status.framework) || '-';

        // 시간 계산
        const isCompleted = status.status === 'COMPLETED';
        let startTime, endTime = status.timestamp ? new Date(status.timestamp) : new Date();
        if (status.startTime) { startTime = new Date(status.startTime); }
        else if (jobId) { const d = jobId.split('-')[0]; startTime = new Date(`${d.substring(0,4)}-${d.substring(4,6)}-${d.substring(6,8)}`); }
        document.getElementById('modalCompletionTime').textContent = isCompleted ? endTime.toLocaleString('ko-KR') : '-';
        let dur = (isCompleted && startTime && !isNaN(startTime.getTime())) ? Math.max(1, Math.round((endTime - startTime) / 60000)) : '-';
        document.getElementById('modalDuration').textContent = dur === '-' ? '-' : dur + '분';

        // 다운로드 링크
        const dlSection = document.getElementById('modalDownloadSection');
        const dlLinks = document.getElementById('modalDownloadLinks');
        dlLinks.innerHTML = '';
        dlSection.style.display = 'none';

        if (status.status === 'COMPLETED') {
            // auditHistory에 resultFiles가 있으면 재사용, 없으면 API 호출
            let files = status.resultFiles || [];
            if (files.length === 0) {
                try {
                    const res = await fetchWithAuth(`${API_CONFIG.endpoints.getResults}/${jobId}`);
                    files = (res && res.jobs && res.jobs.length > 0) ? (res.jobs[0].resultFiles || []) : (res.resultFiles || []);
                } catch (e) { console.error('[viewJobDetails] 결과 파일 조회 실패:', e); }
            }
            if (files.length > 0) {
                generateDownloadLinksTo(files, status.framework || '', dlLinks);
                dlSection.style.display = 'block';
            }
        }

        // 모달 열기
        document.getElementById('detailModal').classList.add('active');
    } catch (error) {
        console.error('[viewJobDetails] 상세보기 실패:', error);
        showNotification('작업 상세 정보를 불러올 수 없습니다.', 'error');
    }
}

function closeDetailModal(e) {
    if (!e || e.target === e.currentTarget) document.getElementById('detailModal').classList.remove('active');
}
document.addEventListener('keydown', function(e) { if (e.key === 'Escape') closeDetailModal(); });

function generateDownloadLinksTo(resultFiles, framework, container) {
    let filtered = [];
    if (framework === 'kisa_isms_p_2023_korean_aws_custom') {
        filtered = resultFiles.filter(f => { const n = f.fileName || f.split('/').pop(); return n.includes('report') && n.endsWith('.html'); });
    } else {
        filtered = resultFiles.filter(f => { const n = f.fileName || f.split('/').pop(); return !n.includes('prowler-summary') && !n.includes('customer_info') && !n.includes('report-') && (n.endsWith('.html') || n.endsWith('.csv') || n.endsWith('.json')); });
    }
    if (filtered.length === 0) { container.innerHTML = '<p>다운로드 가능한 파일이 없습니다.</p>'; return; }
    filtered.forEach(file => {
        const fileName = file.fileName || file.split('/').pop();
        const fileUrl = file.downloadUrl || file.url || file;
        const fileSize = file.size ? formatFileSize(file.size) : '-';
        const div = document.createElement('div');
        div.className = 'download-link';
        div.innerHTML = `<div><a href="${fileUrl}" target="_blank">${fileName}</a></div><div style="display:flex;align-items:center;gap:10px"><span class="file-size">${fileSize}</span><button onclick="downloadFile('${fileUrl}','${fileName}')" class="download-btn" title="다운로드"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> 다운로드</button></div>`;
        container.appendChild(div);
    });
}

/**
 * 히스토리 로드
 */
async function loadAuditHistory() {
    currentHistoryPage = 1;
    try {
        console.log(`[loadAuditHistory] Loading ${currentView}...`);
        console.log(`[loadAuditHistory] Current username: ${currentUsername}`);
        
        // 날짜 필터 값 가져오기
        const daysFilter = document.getElementById('daysFilter');
        const days = daysFilter ? daysFilter.value : '7';
        
        // 엔드포인트 선택 (내 작업 vs 전체 작업)
        const endpoint = API_CONFIG.endpoints.myJobs;  // /my-jobs
        const allParam = currentView === 'all-jobs' ? '&all=true' : '';
        
        console.log(`[loadAuditHistory] Fetching from ${endpoint} with days=${days}, all=${currentView === 'all-jobs'}`);
        
        // S3에서 실제 점검 결과 조회 (캐시 방지 + days 파라미터 + all 파라미터)
        const url = `${endpoint}?t=${Date.now()}&days=${days}${allParam}`;
        const response = await fetchWithAuth(url);
        
        console.log(`[loadAuditHistory] Response:`, response);
        
        // 403 에러 처리 (권한 없음)
        if (response && response.error && response.statusCode === 403) {
            console.warn('[loadAuditHistory] 권한 없음 - 내 작업으로 전환');
            alert('전체 작업 조회는 관리자만 가능합니다.');
            toggleJobView('my-jobs');
            return;
        }
        
        if (response && response.jobs) {
            console.log(`[loadAuditHistory] Loaded ${response.jobs.length} jobs`);
            console.log(`[loadAuditHistory] Jobs data:`, response.jobs);
            
            // 최근 10개 점검 결과를 히스토리에 추가
            auditHistory = response.jobs.map(job => ({
                jobId: job.jobId,
                accountId: job.accountId,
                framework: job.framework,
                status: job.status,
                startTime: job.startTime || job.timestamp,
                endTime: job.timestamp,
                timestamp: job.timestamp,
                progress: job.progress,
                message: job.message,
                username: job.username || 'unknown',
                customerName: job.customerName,
                resultFiles: job.resultFiles || []
            }));
            
            updateHistoryTable();
            
            // localStorage에도 저장 (내 작업만)
            if (currentView === 'my-jobs') {
                localStorage.setItem(getUserStorageKey('auditHistory'), JSON.stringify(auditHistory));
            }
            
            console.log('[loadAuditHistory] History updated successfully');
        } else {
            console.log('[loadAuditHistory] No jobs returned from API');
            // API 실패 시 localStorage에서 로드 (내 작업만)
            if (currentView === 'my-jobs') {
                const savedHistory = localStorage.getItem(getUserStorageKey('auditHistory'));
                if (savedHistory) {
                    auditHistory = JSON.parse(savedHistory);
                    updateHistoryTable();
                }
            }
        }
    } catch (error) {
        console.error('[loadAuditHistory] Error:', error);
        // API 실패 시 localStorage에서 로드 (CORS 에러 등은 무시)
        console.log('[loadAuditHistory] API 실패, localStorage에서 로드');
        
        // 오류 시 localStorage에서 로드
        const savedHistory = localStorage.getItem(getUserStorageKey('auditHistory'));
        if (savedHistory) {
            try {
                auditHistory = JSON.parse(savedHistory);
                updateHistoryTable();
            } catch (parseError) {
                console.error('Failed to parse saved history:', parseError);
            }
        }
    }
}

/**
 * 인증이 필요한 API 호출
 */
async function fetchWithAuth(url, options = {}) {
    console.log('[fetchWithAuth] 시작 - URL:', url);
    
    try {
        console.log('[fetchWithAuth] getAuthHeaders 호출');
        const headers = window.getAuthHeaders();
        console.log('[fetchWithAuth] 헤더 생성 완료:', headers);
        
        const fullUrl = API_CONFIG.baseUrl + url;
        console.log('[fetchWithAuth] API 호출:', fullUrl, options);
        
        const response = await fetch(fullUrl, {
            ...options,
            headers: {
                ...headers,
                ...options.headers
            }
        });
        
        console.log('[fetchWithAuth] API 응답 상태:', response.status, response.statusText);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('[fetchWithAuth] API 오류:', errorText);
            
            if (response.status === 401) {
                console.log('[fetchWithAuth] 토큰 갱신 시도');
                // 토큰 만료 시 갱신 시도
                await window.refreshToken();
                const newHeaders = window.getAuthHeaders();
                
                const retryResponse = await fetch(fullUrl, {
                    ...options,
                    headers: {
                        ...newHeaders,
                        ...options.headers
                    }
                });
                
                if (!retryResponse.ok) {
                    const retryErrorText = await retryResponse.text();
                    console.error('[fetchWithAuth] API 재시도 실패:', retryErrorText);
                    throw new Error(`HTTP ${retryResponse.status}: ${retryResponse.statusText}`);
                }
                
                const retryData = await retryResponse.json();
                console.log('[fetchWithAuth] API 재시도 성공:', retryData);
                return retryData;
            } else if (response.status === 403) {
                // 403 Forbidden - JSON 파싱하여 반환 (예외 던지지 않음)
                try {
                    const errorData = JSON.parse(errorText);
                    console.warn('[fetchWithAuth] 403 Forbidden:', errorData);
                    return errorData;  // 에러 객체를 반환 (throw 하지 않음)
                } catch (e) {
                    throw new Error(`HTTP ${response.status}: ${response.statusText} - ${errorText}`);
                }
            } else {
                throw new Error(`HTTP ${response.status}: ${response.statusText} - ${errorText}`);
            }
        }
        
        const data = await response.json();
        console.log('[fetchWithAuth] API 응답 데이터:', data);
        return data;
        
    } catch (error) {
        console.error('[fetchWithAuth] 에러 발생:', error);
        throw error;
    }
}

/**
 * 알림 표시
 */
function showNotification(message, type = 'info') {
    // 간단한 알림 구현 (실제로는 더 정교한 토스트 알림 사용 가능)
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 4px;
        color: white;
        font-weight: 500;
        z-index: 1000;
        max-width: 300px;
        background: ${type === 'error' ? '#e74c3c' : type === 'success' ? '#27ae60' : '#3498db'};
    `;
    
    document.body.appendChild(notification);
    
    // 3초 후 제거
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

/**
 * 상태 업데이트 시뮬레이션 (API가 없을 때 테스트용)
 */
function simulateStatusUpdate() {
    if (!currentJobId) return;
    
    const statuses = [
        { status: 'PENDING', progress: 0, currentStep: '점검 준비 중...' },
        { status: 'RUNNING', progress: 20, currentStep: 'Main Payer 계정 접근 중...' },
        { status: 'RUNNING', progress: 40, currentStep: '고객 계정 접근 중...' },
        { status: 'RUNNING', progress: 60, currentStep: 'SCR 점검 실행 중...' },
        { status: 'RUNNING', progress: 80, currentStep: '결과 파일 업로드 중...' },
        { status: 'COMPLETED', progress: 100, currentStep: '점검 완료' }
    ];
    
    const currentProgress = parseInt(document.getElementById('progressFill').style.width) || 0;
    const nextStatus = statuses.find(s => s.progress > currentProgress) || statuses[statuses.length - 1];
    
    updateStatusDisplay(nextStatus);
    
    if (nextStatus.status === 'COMPLETED') {
        stopStatusMonitoring();
        showResultsSection({
            ...nextStatus,
            startTime: new Date(Date.now() - 300000).toISOString(), // 5분 전
            resultFiles: [
                's3://prowler-results-test/jobs/' + currentJobId + '/scr-report.html',
                's3://prowler-results-test/jobs/' + currentJobId + '/scr-findings.json'
            ]
        });
    }
}

/**
 * 최근 점검 상태 자동 감지 (서버에서 실제 실행 중인 점검 포함)
 */
async function checkForRecentAudits() {
    try {
        console.log('[checkForRecentAudits] 최근 점검 상태 감지 시작');
        
        // 이미 진행 중인 점검이 있으면 스킵
        if (currentJobId) {
            console.log('[checkForRecentAudits] 이미 진행 중인 점검 있음, 스킵:', currentJobId);
            return;
        }
        
        // 서버에서 사용자의 모든 작업 조회
        console.log('[checkForRecentAudits] 서버에서 작업 목록 조회');
        const response = await fetchWithAuth(API_CONFIG.endpoints.myJobs);
        console.log('[checkForRecentAudits] 조회된 작업 개수:', response.jobs ? response.jobs.length : 0);
        
        if (!response.jobs || response.jobs.length === 0) {
            console.log('[checkForRecentAudits] 작업 없음');
            return;
        }
        
        // 현재 사용자의 진행 중인 작업 찾기
        const currentUser = getAuditUsername();
        const runningJob = response.jobs.find(job => 
            job.username === currentUser && 
            (job.status === 'RUNNING' || job.status === 'PENDING' || job.status === 'STARTING')
        );
        
        if (runningJob) {
            console.log('[checkForRecentAudits] 진행 중인 점검 발견:', runningJob.jobId);
            currentJobId = runningJob.jobId;
            
            // localStorage에 현재 진행 중인 점검으로 설정
            localStorage.setItem(getUserStorageKey('ongoingAudit'), JSON.stringify({
                jobId: runningJob.jobId,
                accountId: runningJob.accountId,
                framework: runningJob.framework,
                outputFormat: runningJob.outputFormat,
                customerName: runningJob.customerName,
                isExternal: runningJob.isExternal || false,
                startTime: runningJob.timestamp
            }));
            
            // UI 복원
            showStatusSection({
                accountId: runningJob.accountId,
                framework: runningJob.framework,
                outputFormat: runningJob.outputFormat,
                customerName: runningJob.customerName,
                isExternal: runningJob.isExternal || false
            });
            
            updateStatusDisplay(runningJob);
            startStatusMonitoring();
            
            showNotification(`진행 중인 점검을 발견했습니다: ${runningJob.jobId.substring(0, 20)}...`, 'info');
        } else {
            console.log('[checkForRecentAudits] 진행 중인 점검 없음');
        }
        
        console.log('[checkForRecentAudits] 최근 점검 상태 감지 완료');
    } catch (error) {
        console.log('최근 점검 감지 실패:', error);
    }
}

/**
 * 최근 점검 목록에 추가
 */
function addToRecentJobs(jobInfo) {
    const recentJobs = JSON.parse(localStorage.getItem(getUserStorageKey('recentJobs')) || '[]');
    
    // 중복 제거
    const filteredJobs = recentJobs.filter(job => job.jobId !== jobInfo.jobId);
    
    // 새 점검을 맨 앞에 추가
    filteredJobs.unshift(jobInfo);
    
    // 최대 10개까지만 유지
    const limitedJobs = filteredJobs.slice(0, 10);
    
    localStorage.setItem(getUserStorageKey('recentJobs'), JSON.stringify(limitedJobs));
}

/**
 * Job 모니터링 시작 (auth.js에서 호출)
 */
function startJobMonitoring(jobId, jobInfo) {
    console.log(`[startJobMonitoring] Job 복원: ${jobId} (${jobInfo.progress}%)`);
    
    // 현재 Job ID 설정
    currentJobId = jobId;
    
    // UI 업데이트
    if (jobInfo) {
        updateProgress(jobInfo.progress || 0, jobInfo.message || '스캔 중...');
        
        // 점검 진행 중 UI 표시
        const startBtn = document.getElementById('startAuditBtn');
        const stopBtn = document.getElementById('stopAuditBtn');
        const progressContainer = document.getElementById('progressContainer');
        
        if (startBtn) startBtn.disabled = true;
        if (stopBtn) stopBtn.disabled = false;
        if (progressContainer) progressContainer.style.display = 'block';
    }
    
    // 상태 모니터링 시작
    startStatusMonitoring();
}

// 전역으로 노출
window.startJobMonitoring = startJobMonitoring;

/**
 * 스캔 중단
 */
async function terminateScan(jobId) {
    // 버튼에서 호출될 때는 jobId가 없으므로 currentJobId 사용
    const targetJobId = jobId || currentJobId;
    
    if (!targetJobId) {
        showNotification('중단할 스캔이 없습니다.', 'error');
        return;
    }
    
    // 실행 방식 확인
    let executionMode = 'EC2'; // 기본값
    try {
        const status = await fetchWithAuth(`${API_CONFIG.endpoints.checkStatus}/${targetJobId}`);
        executionMode = status.executionMode || 'ONDEMAND';
    } catch (error) {
        console.warn('Failed to get execution mode, using default');
    }
    
    // 실행 방식에 따른 안내 문구
    const warningMessage = executionMode === 'FARGATE' 
        ? '실행 중인 Fargate Task가 종료됩니다.'
        : '실행 중인 EC2 인스턴스가 종료됩니다.';
    
    if (!confirm(`Job ID: ${targetJobId}\n\n정말로 이 스캔을 중단하시겠습니까?\n${warningMessage}`)) {
        return;
    }
    
    try {
        showNotification('스캔을 중단하는 중...', 'info');
        
        const response = await fetchWithAuth(API_CONFIG.endpoints.terminateScan, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ jobId: targetJobId })
        });
        
        showNotification('스캔이 중단되었습니다.', 'success');
        
        // 현재 진행 중인 Job이면 모니터링 중지
        if (currentJobId === targetJobId) {
            console.log('[terminateScan] 현재 진행 중인 Job 중단, 모니터링 중지');
            stopStatusMonitoring();
        }
        
        // 히스토리 즉시 새로고침
        loadAuditHistory();
        
    } catch (error) {
        console.error('Failed to terminate scan:', error);
        showNotification(`스캔 중단 실패: ${error.message}`, 'error');
    }
}

/**
 * 작업 삭제
 */
async function deleteJob(jobId) {
    if (!confirm(`Job ID: ${jobId}\n\n정말로 이 작업을 삭제하시겠습니까?\n\n⚠️ 경고:\n- S3에 저장된 모든 파일이 삭제됩니다\n- 이 작업은 되돌릴 수 없습니다`)) {
        return;
    }
    
    try {
        showNotification('작업을 삭제하는 중...', 'info');
        
        const response = await fetchWithAuth(API_CONFIG.endpoints.deleteJob, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                jobId: jobId,
                username: getAuditUsername(),
                isAdmin: isAdmin()
            })
        });
        
        showNotification(`작업이 삭제되었습니다. (${response.deletedFiles}개 파일 삭제)`, 'success');
        
        // 히스토리 즉시 새로고침
        loadAuditHistory();
        
    } catch (error) {
        console.error('Failed to delete job:', error);
        showNotification(`작업 삭제 실패: ${error.message}`, 'error');
    }
}

/**
 * 전체 체크박스 토글
 */
function toggleAllCheckboxes(checkbox) {
    const checkboxes = document.querySelectorAll('.job-checkbox');
    checkboxes.forEach(cb => cb.checked = checkbox.checked);
}

/**
 * 선택된 작업 일괄 삭제
 */
async function deleteSelectedJobs() {
    const checkboxes = document.querySelectorAll('.job-checkbox:checked');
    const selectedJobIds = Array.from(checkboxes).map(cb => cb.value);
    
    if (selectedJobIds.length === 0) {
        showNotification('삭제할 작업을 선택해주세요.', 'warning');
        return;
    }
    
    if (!confirm(`선택한 ${selectedJobIds.length}개의 작업을 삭제하시겠습니까?\n\n⚠️ 경고:\n- S3에 저장된 모든 파일이 삭제됩니다\n- 이 작업은 되돌릴 수 없습니다`)) {
        return;
    }
    
    try {
        showNotification(`${selectedJobIds.length}개 작업을 삭제하는 중...`, 'info');
        
        let successCount = 0;
        let failCount = 0;
        const errors = [];
        
        for (const jobId of selectedJobIds) {
            try {
                console.log(`[deleteSelectedJobs] Deleting job: ${jobId}`);
                
                const data = await fetchWithAuth(API_CONFIG.endpoints.deleteJob, {
                    method: 'POST',
                    body: JSON.stringify({ 
                        jobId: jobId,
                        username: getAuditUsername(),
                        isAdmin: isAdmin()
                    })
                });
                console.log(`[deleteSelectedJobs] Deleted job ${jobId}:`, data);
                successCount++;
            } catch (error) {
                console.error(`[deleteSelectedJobs] Failed to delete job ${jobId}:`, error);
                errors.push(`${jobId}: ${error.message}`);
                failCount++;
            }
        }
        
        if (failCount === 0) {
            showNotification(`${successCount}개 작업이 삭제되었습니다.`, 'success');
        } else {
            showNotification(`${successCount}개 성공, ${failCount}개 실패\n${errors.join('\n')}`, 'warning');
            console.error('[deleteSelectedJobs] Errors:', errors);
        }
        
        // 체크박스 초기화
        const selectAll = document.getElementById('selectAllJobs');
        if (selectAll) selectAll.checked = false;
        
        // 히스토리 즉시 새로고침 (2초 대기 후 - S3 반영 시간)
        setTimeout(async () => {
            console.log('[deleteSelectedJobs] Refreshing history...');
            await loadAuditHistory();
        }, 2000);
        
    } catch (error) {
        console.error('[deleteSelectedJobs] Failed to delete jobs:', error);
        showNotification(`작업 삭제 실패: ${error.message}`, 'error');
    }
}

// 전역으로 노출
window.terminateScan = terminateScan;
window.deleteJob = deleteJob;
window.toggleAllCheckboxes = toggleAllCheckboxes;
window.deleteSelectedJobs = deleteSelectedJobs;


/**
 * CloudFormation 템플릿 다운로드
 */
function downloadCloudFormationTemplate() {
    const customRoleName = document.getElementById('roleName')?.value?.trim() || 'SaltwareCrossAccount';
    const customExternalId = document.getElementById('externalId')?.value?.trim() || 'REDACTED_EXTERNAL_ID';
    const template = `AWSTemplateFormatVersion: '2010-09-09'
Description: 'Saltware Prowler 외부 계정 스캔을 위한 Cross-Account Role 설정'

Metadata:
  AWS::CloudFormation::Interface:
    ParameterGroups:
      - Label:
          default: "Saltware Prowler 설정"
        Parameters:
          - MainPayerAccountId
          - ExternalId
    ParameterLabels:
      MainPayerAccountId:
        default: "Main Payer 계정 ID"
      ExternalId:
        default: "External ID (보안 인증)"

Parameters:
  MainPayerAccountId:
    Type: String
    Description: 'Saltware Main Payer 계정 ID (변경하지 마세요)'
    Default: 'REDACTED_ACCOUNT_ID'
    AllowedPattern: '[0-9]{12}'
    ConstraintDescription: '12자리 AWS 계정 ID를 입력하세요'
  
  ExternalId:
    Type: String
    Description: 'External ID (변경하지 마세요)'
    Default: '${customExternalId}'
    NoEcho: true
    MinLength: 2
    MaxLength: 1224

Resources:
  SaltwareCrossAccountRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: ${customRoleName}
      Description: 'Saltware Prowler Security Scan Cross-Account Role'
      MaxSessionDuration: 3600
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Sid: AllowSaltwareMainPayerAssume
            Effect: Allow
            Principal:
              AWS: !Sub 'arn:aws:iam::\${MainPayerAccountId}:role/crossaccount'
            Action: 'sts:AssumeRole'
            Condition:
              StringEquals:
                'sts:ExternalId': !Ref ExternalId
      ManagedPolicyArns:
        - 'arn:aws:iam::aws:policy/SecurityAudit'
        - 'arn:aws:iam::aws:policy/job-function/ViewOnlyAccess'
      Policies:
        - PolicyName: ProwlerAdditionalPermissions
          PolicyDocument:
            Version: '2012-10-17'
            Statement:
              - Sid: ProwlerAdditionalReadPermissions
                Effect: Allow
                Action:
                  - 'account:Get*'
                  - 'account:List*'
                  - 'ds:Describe*'
                  - 'ds:List*'
                  - 'ec2:GetEbsEncryptionByDefault'
                  - 'ecr:Describe*'
                  - 'support:Describe*'
                  - 'tag:GetResources'
                Resource: '*'
      Tags:
        - Key: Purpose
          Value: Prowler-Security-Scan
        - Key: ManagedBy
          Value: Saltware

Outputs:
  RoleArn:
    Description: 'SaltwareCrossAccount Role ARN'
    Value: !GetAtt SaltwareCrossAccountRole.Arn
  
  RoleName:
    Description: 'Role 이름'
    Value: !Ref SaltwareCrossAccountRole
  
  AccountId:
    Description: '현재 계정 ID'
    Value: !Ref AWS::AccountId
  
  SetupComplete:
    Description: '설정 완료'
    Value: '✅ 외부 계정 설정 완료. Prowler 웹 UI에서 이 계정 ID를 입력하여 스캔을 시작할 수 있습니다.'`;

    try {
        // Blob 생성 및 다운로드
        const blob = new Blob([template], { type: 'text/yaml' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'saltware-scr-external-account-setup.yaml';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        showNotification('CloudFormation 템플릿이 다운로드되었습니다. 외부 계정의 CloudFormation 콘솔에서 스택을 생성하세요.', 'success');
    } catch (error) {
        console.error('템플릿 다운로드 실패:', error);
        showNotification('템플릿 다운로드에 실패했습니다.', 'error');
    }
}
