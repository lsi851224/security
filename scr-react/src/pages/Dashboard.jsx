import { useState, useEffect, useCallback, useRef } from 'react'
import Layout from '../components/Layout'
import MultiAccountSelector from '../components/MultiAccountSelector'
import StatusBadge from '../components/StatusBadge'
import ProgressBar from '../components/ProgressBar'
import Modal from '../components/Modal'
import Notification from '../components/Notification'
import Spinner from '../components/Spinner'
import { useAuth } from '../contexts/AuthContext'
import { loadAccounts as apiLoadAccounts, startAudit as apiStartAudit, checkStatus as apiCheckStatus, getResults as apiGetResults, loadJobs, terminateScan as apiTerminate, loadSchedules, deleteJob as apiDeleteJob } from '../services/api'
import { FRAMEWORKS, getFrameworkDisplayName } from '../services/config'
import { getCurrentUsername, isAdmin as checkAdmin } from '../services/auth'
import { formatDuration, isJobFinished, formatBytes } from '../utils/duration'

function getUserStorageKey(key) {
  return `${key}_${getCurrentUsername() || 'user'}`
}

export default function Dashboard() {
  const auth = useAuth()
  const [accounts, setAccounts] = useState([])
  const [accountsLoading, setAccountsLoading] = useState(false)

  const [accountIds, setAccountIds] = useState([])

  const handleAccountsChange = (ids) => {
    setAccountIds(ids)
    setCustomerNames(prev => {
      const next = { ...prev }
      ids.forEach(id => {
        if (!(id in next)) {
          const acc = accounts.find(a => a.id === id)
          next[id] = acc?.name || id
        }
      })
      return next
    })
  }
  const [framework, setFramework] = useState('')
  const [customerNames, setCustomerNames] = useState({})
  const [roleName, setRoleName] = useState('SaltwareCrossAccount')
  const [externalId, setExternalId] = useState('REDACTED_EXTERNAL_ID')
  const [showRoleConfig, setShowRoleConfig] = useState(false)
  const [isExternal, setIsExternal] = useState(false)
  const [extAccounts, setExtAccounts] = useState([])
  const [extInput, setExtInput] = useState({ id: '', name: '' })
  const [submitting, setSubmitting] = useState(false)

  // 복수 Job 모니터링
  const [scanJobs, setScanJobs] = useState([])
  const intervalsRef = useRef({})
  const failCountsRef = useRef({})

  const [history, setHistory] = useState([])
  const [viewMode, setViewMode] = useState('my-jobs')
  const [daysFilter, setDaysFilter] = useState('7')
  const [selectedJobIds, setSelectedJobIds] = useState([])
  const [historyPage, setHistoryPage] = useState(1)
  const HISTORY_PAGE_SIZE = 10
  const [detailModal, setDetailModal] = useState(null)
  const [modalFiles, setModalFiles] = useState([])
  const [notification, setNotification] = useState(null)
  const [kpi, setKpi] = useState({ total: 0, thisMonth: 0, accounts: 0, schedules: 0, lastTime: null })
  const notify = useCallback((msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() }), [])

  const doLoadAccounts = useCallback(async () => {
    setAccountsLoading(true)
    try {
      const controller = new AbortController()
      const d = await apiLoadAccounts({ signal: controller.signal })
      setAccounts(d || [])
      notify(`${(d||[]).length}개 계정 로드`, 'success')
    }
    catch (e) {
      if (e.name !== 'AbortError') notify(`계정 로드 실패: ${e.message}`, 'error')
    }
    finally { setAccountsLoading(false) }
  }, [notify])

  const doLoadHistory = useCallback(async () => {
    try {
      const res = await loadJobs({ days: daysFilter, all: viewMode === 'all-jobs' })
      if (res?.jobs) setHistory(res.jobs.map(j => ({
        jobId: j.jobId, accountId: j.accountId, framework: j.framework,
        status: j.status, startTime: j.startTime || j.timestamp,
        timestamp: j.timestamp,
        username: j.username || '-', customerName: j.customerName, resultFiles: j.resultFiles || [],
        message: j.message || '',
      })))
    } catch {}
  }, [daysFilter, viewMode])

  useEffect(() => { doLoadAccounts(); doLoadHistory() }, [doLoadAccounts, doLoadHistory])
  useEffect(() => { doLoadHistory() }, [daysFilter, viewMode])
  useEffect(() => { setHistoryPage(1) }, [daysFilter, viewMode, history])

  // KPI 데이터 로드
  useEffect(() => {
    const loadKpi = async () => {
      try {
        const [allJobs, schedules] = await Promise.all([
          loadJobs({ days: 0, all: true }).catch(() => ({ jobs: [] })),
          loadSchedules().catch(() => [])
        ])
        const jobs = allJobs?.jobs || []
        const completed = jobs.filter(j => j.status === 'COMPLETED')
        const now = new Date()
        const thisMonth = completed.filter(j => {
          const d = new Date(j.startTime || j.timestamp)
          return d.getMonth() === now.getMonth() && d.getFullYear() === now.getFullYear()
        })
        const uniqueAccounts = new Set(completed.map(j => j.accountId)).size
        const activeSchedules = (Array.isArray(schedules) ? schedules : []).filter(s => s.enabled !== false).length
        const lastJob = completed[0]
        setKpi({
          total: completed.length,
          thisMonth: thisMonth.length,
          accounts: uniqueAccounts,
          schedules: activeSchedules,
          lastTime: lastJob?.startTime || lastJob?.timestamp || null,
        })
      } catch {}
    }
    loadKpi()
  }, [])

  const stopMonitoring = useCallback((jobId) => {
    if (jobId) {
      if (intervalsRef.current[jobId]) { clearInterval(intervalsRef.current[jobId]); delete intervalsRef.current[jobId] }
      delete failCountsRef.current[jobId]
    } else {
      Object.values(intervalsRef.current).forEach(clearInterval)
      intervalsRef.current = {}
      failCountsRef.current = {}
    }
  }, [])

  const doCheckStatus = useCallback(async (jobId) => {
    try {
      const st = await apiCheckStatus(jobId)
      setScanJobs(prev => prev.map(j => j.jobId === jobId ? { ...j, ...st, progress: st.progress || 0, stepText: st.message || st.currentStep || '' } : j))
      if (st.status === 'FAILED') { stopMonitoring(jobId); notify(`점검 실패 (${st.accountId || jobId}): ${st.errorMessage || ''}`, 'error') }
      else if (st.status === 'Terminated' || st.status === 'TERMINATED') { stopMonitoring(jobId); notify(`점검 중단됨 (${st.accountId || jobId})`, 'info') }
      else if (st.status === 'COMPLETED') {
        stopMonitoring(jobId)
        let files = []
        for (let i = 0; i < 6; i++) {
          try {
            const r = await apiGetResults(jobId)
            files = r?.jobs?.[0]?.resultFiles || r?.resultFiles || []
            if (files.length > 0) break
          } catch {}
          await new Promise(r => setTimeout(r, 5000))
        }
        setScanJobs(prev => prev.map(j => j.jobId === jobId ? { ...j, status: 'COMPLETED', resultFiles: files, stepText: '✅ 점검 완료' } : j))
        notify(`점검 완료 (${st.accountId || jobId})`, 'success'); doLoadHistory()
      }
      failCountsRef.current[jobId] = 0
    } catch {
      failCountsRef.current[jobId] = (failCountsRef.current[jobId] || 0) + 1
      if (failCountsRef.current[jobId] >= 3) { stopMonitoring(jobId); notify('상태 확인 실패', 'error') }
    }
  }, [stopMonitoring, notify, doLoadHistory])

  const startMonitoring = useCallback((jobId) => {
    stopMonitoring(jobId); doCheckStatus(jobId)
    intervalsRef.current[jobId] = setInterval(() => doCheckStatus(jobId), 5000)
  }, [stopMonitoring, doCheckStatus])

  useEffect(() => {
    const saved = localStorage.getItem(getUserStorageKey('ongoingAudits'))
    if (!saved) return
    try {
      const infos = JSON.parse(saved)
      if (!Array.isArray(infos) || infos.length === 0) return
      infos.forEach(info => {
        apiCheckStatus(info.jobId).then(st => {
          if (['QUEUED','RUNNING','PENDING','STARTING'].includes(st.status)) {
            setScanJobs(prev => {
              if (prev.find(j => j.jobId === info.jobId)) return prev
              return [...prev, { jobId: info.jobId, accountId: info.accountId, framework: info.framework, status: st.status, progress: st.progress || 0, stepText: st.message || '', resultFiles: [] }]
            })
            startMonitoring(info.jobId)
          }
        }).catch(() => {})
      })
      notify('진행 중인 점검 복원', 'info')
    } catch { localStorage.removeItem(getUserStorageKey('ongoingAudits')) }
  }, [])
  useEffect(() => () => stopMonitoring(), [stopMonitoring])

  // [A] 출처 무관 진행 뷰: 서버에서 현재 활성(QUEUED/STARTING/RUNNING) 점검을 가져와
  // 진행 섹션에 병합 + 폴링 시작. (스케줄 자동 실행 / 신청 승인으로 시작된 점검 포함)
  useEffect(() => {
    let cancelled = false
    loadJobs({ days: 1, all: !!auth.isAdmin }).then(res => {
      if (cancelled) return
      const ACTIVE = ['QUEUED', 'PENDING', 'STARTING', 'RUNNING']
      const STALE_MS = 2 * 60 * 60 * 1000  // 2시간 초과 활성 = 좀비로 간주, 제외
      const now = Date.now()
      const active = (res?.jobs || []).filter(j => {
        if (!ACTIVE.includes(j.status)) return false
        const t = j.startTime || j.timestamp
        const ts = t ? new Date(t).getTime() : 0
        // 시작 시각이 없거나 2시간 초과한 활성 레코드는 좀비/잔재로 보고 제외
        if (!ts || (now - ts) > STALE_MS) return false
        return true
      })
      if (active.length === 0) return
      setScanJobs(prev => {
        const have = new Set(prev.map(j => j.jobId))
        const add = active.filter(j => !have.has(j.jobId)).map(j => ({
          jobId: j.jobId,
          accountId: j.accountId,
          accountName: j.customerName || j.accountId,
          framework: j.framework,
          status: j.status,
          progress: 0,
          stepText: '진행 상태 확인 중...',
          resultFiles: [],
          source: 'server',
        }))
        return add.length ? [...prev, ...add] : prev
      })
      active.forEach(j => startMonitoring(j.jobId))
    }).catch(() => {})
    return () => { cancelled = true }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [auth.isAdmin])

  const downloadCfnTemplate = (rName, extId) => {
    const template = `AWSTemplateFormatVersion: '2010-09-09'
Description: 'Saltware Prowler 외부 계정 스캔을 위한 Cross-Account Role 설정'
Parameters:
  MainPayerAccountId:
    Type: String
    Description: 'Saltware Main Payer 계정 ID'
    Default: 'REDACTED_ACCOUNT_ID'
    AllowedPattern: '[0-9]{12}'
  ExternalId:
    Type: String
    Description: 'External ID'
    Default: '${extId || 'REDACTED_EXTERNAL_ID'}'
    NoEcho: true
    MinLength: 2
    MaxLength: 1224
Resources:
  SaltwareCrossAccountRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: ${rName || 'SaltwareCrossAccount'}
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
  SetupComplete:
    Description: '설정 완료'
    Value: '설정 완료. SCR 웹 UI에서 이 계정 ID를 입력하여 스캔을 시작할 수 있습니다.'`
    const blob = new Blob([template], { type: 'text/yaml' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = 'saltware-scr-external-account-setup.yaml'
    document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url)
    notify('CloudFormation 템플릿이 다운로드되었습니다.', 'success')
  }

  const handleStartAudit = async (e) => {
    e.preventDefault()
    const aids = isExternal ? extAccounts.map(a => a.id) : accountIds
    if (!aids.length) { notify('계정을 선택해주세요.', 'error'); return }
    if (!framework) { notify('프레임워크를 선택해주세요.', 'error'); return }
    setSubmitting(true)
    const newJobs = []
    const savedAudits = JSON.parse(localStorage.getItem(getUserStorageKey('ongoingAudits')) || '[]')
    for (const aid of aids) {
      try {
        const accName = isExternal ? (extAccounts.find(a => a.id === aid)?.name || `외부-${aid}`) : (accounts.find(a => a.id === aid)?.name || aid)
        const cfg = { accountId: aid, framework, customerName: isExternal ? accName : (customerNames[aid] || accName), isExternal, outputFormat: 'html json-ocsf csv', roleName, externalId }
        const res = await apiStartAudit(cfg)
        if (!res.jobId) continue
        const job = { jobId: res.jobId, accountId: aid, accountName: accName, framework, status: res.status || 'QUEUED', progress: 0, stepText: res.status === 'QUEUED' ? '대기열에서 순서 대기 중...' : '점검 준비 중...', resultFiles: [] }
        newJobs.push(job)
        savedAudits.push({ jobId: res.jobId, accountId: aid, framework, startTime: new Date().toISOString() })
      } catch (err) { notify(`${aid} 시작 실패: ${err.message}`, 'error') }
    }
    if (newJobs.length > 0) {
      setScanJobs(prev => [...prev, ...newJobs])
      localStorage.setItem(getUserStorageKey('ongoingAudits'), JSON.stringify(savedAudits))
      newJobs.forEach(j => startMonitoring(j.jobId))
      notify(`${newJobs.length}개 계정 점검 시작`, 'success')
    }
    setSubmitting(false)
  }

  const handleTerminate = async (jobId) => {
    if (!jobId || !confirm('스캔을 중단하시겠습니까?')) return
    try {
      await apiTerminate(jobId); stopMonitoring(jobId)
      setScanJobs(prev => prev.map(j => j.jobId === jobId ? { ...j, status: 'TERMINATED', stepText: '중단됨' } : j))
      const saved = JSON.parse(localStorage.getItem(getUserStorageKey('ongoingAudits')) || '[]')
      localStorage.setItem(getUserStorageKey('ongoingAudits'), JSON.stringify(saved.filter(s => s.jobId !== jobId)))
      notify('중단 완료', 'success'); doLoadHistory()
    } catch (e) { notify(`중단 실패: ${e.message}`, 'error') }
  }

  const clearFinishedJobs = () => {
    setScanJobs(prev => prev.filter(j => ['QUEUED','PENDING','STARTING','RUNNING'].includes(j.status)))
  }

  const openDetail = async (item) => {
    setDetailModal(item); setModalFiles([])
    if (item.status === 'COMPLETED') {
      let f = item.resultFiles || []
      if (!f.length) { try { const r = await apiGetResults(item.jobId); f = r?.jobs?.[0]?.resultFiles || r?.resultFiles || [] } catch {} }
      setModalFiles(f)
    }
  }

  const handleDeleteJob = async (item) => {
    if (!confirm(`점검 이력을 삭제하시겠습니까?\n\nJob ID: ${item.jobId}\n\n관련 결과 파일과 기록이 모두 삭제되며 복구할 수 없습니다.`)) return
    try {
      await apiDeleteJob(item.jobId, item.username, true)
      notify('점검 이력이 삭제되었습니다.', 'success')
      doLoadHistory()
    } catch (e) {
      notify(`삭제 실패: ${e.message}`, 'error')
    }
  }

  const toggleSelectJob = (jobId) => {
    setSelectedJobIds(prev => prev.includes(jobId) ? prev.filter(id => id !== jobId) : [...prev, jobId])
  }

  const toggleSelectAll = () => {
    const pageIds = pagedHistory.map(h => h.jobId)
    const allSelected = pageIds.length > 0 && pageIds.every(id => selectedJobIds.includes(id))
    if (allSelected) setSelectedJobIds(prev => prev.filter(id => !pageIds.includes(id)))
    else setSelectedJobIds(prev => [...new Set([...prev, ...pageIds])])
  }

  const handleBulkDelete = async () => {
    if (selectedJobIds.length === 0) return
    if (!confirm(`선택한 ${selectedJobIds.length}건의 점검 이력을 삭제하시겠습니까?\n\n관련 결과 파일과 기록이 모두 삭제되며 복구할 수 없습니다.`)) return
    const targets = history.filter(h => selectedJobIds.includes(h.jobId))
    let ok = 0, fail = 0
    for (const item of targets) {
      try {
        await apiDeleteJob(item.jobId, item.username, true)
        ok++
      } catch { fail++ }
    }
    notify(`${ok}건 삭제 완료${fail ? `, ${fail}건 실패` : ''}`, fail ? 'error' : 'success')
    setSelectedJobIds([])
    doLoadHistory()
  }

  const filterFiles = (files, fw) => {
    if (!files?.length) return []
    if (fw === 'kisa_isms_p_2023_korean_aws_custom') return files.filter(f => {
      const n = f.fileName || ''
      return (n.includes('report') && n.endsWith('.html')) || (n.includes('scr-details') && n.endsWith('.zip'))
    })
    return files.filter(f => { const n = f.fileName||''; return !n.includes('prowler-summary') && !n.includes('customer_info') && !n.includes('report-') && (n.endsWith('.html')||n.endsWith('.csv')||n.endsWith('.json')||n.endsWith('.zip')) })
  }

  const activeJobs = scanJobs.filter(j => ['QUEUED','PENDING','STARTING','RUNNING'].includes(j.status))
  const isScanning = activeJobs.length > 0

  // 히스토리 페이지네이션
  const historyTotalPages = Math.max(1, Math.ceil(history.length / HISTORY_PAGE_SIZE))
  const historyPageSafe = Math.min(historyPage, historyTotalPages)
  const pagedHistory = history.slice((historyPageSafe - 1) * HISTORY_PAGE_SIZE, historyPageSafe * HISTORY_PAGE_SIZE)

  return (
    <Layout title="Dashboard">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

      {/* KPI 카드 */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 16, marginBottom: 20 }}>
        <div style={c.kpiCard}>
          <div style={c.kpiIcon}>📊</div>
          <div><div style={c.kpiLabel}>총 점검</div><div style={c.kpiValue}>{kpi.total}<span style={c.kpiUnit}>건</span></div></div>
        </div>
        <div style={c.kpiCard}>
          <div style={c.kpiIcon}>📅</div>
          <div><div style={c.kpiLabel}>이번 달</div><div style={c.kpiValue}>{kpi.thisMonth}<span style={c.kpiUnit}>건</span></div></div>
        </div>
        <div style={c.kpiCard}>
          <div style={c.kpiIcon}>🏢</div>
          <div><div style={c.kpiLabel}>점검 계정</div><div style={c.kpiValue}>{kpi.accounts}<span style={c.kpiUnit}>개</span></div></div>
        </div>
        <div style={c.kpiCard}>
          <div style={c.kpiIcon}>⏰</div>
          <div><div style={c.kpiLabel}>활성 스케줄</div><div style={c.kpiValue}>{kpi.schedules}<span style={c.kpiUnit}>개</span></div></div>
        </div>
        <div style={c.kpiCard}>
          <div style={c.kpiIcon}>🔄</div>
          <div><div style={c.kpiLabel}>최근 점검</div><div style={{ fontSize: 14, fontWeight: 600, color: '#333' }}>{kpi.lastTime ? timeAgo(kpi.lastTime) : '-'}</div></div>
        </div>
      </div>

      {/* 보안 점검 설정 */}
      <div style={c.card}>
        <div style={c.cardHeader}>
          <h3 style={c.cardTitle}>보안 점검 설정</h3>
        </div>
        <form onSubmit={handleStartAudit} style={{ padding: 20 }}>
          <div style={c.formRow}>
            <div style={{ flex: 1 }}>
              <label style={c.label}>대상 계정</label>
              <MultiAccountSelector accounts={accounts} selected={accountIds} onChange={handleAccountsChange} disabled={isExternal} max={30} />
              <button type="button" onClick={doLoadAccounts} disabled={accountsLoading} style={c.smallBtn}>{accountsLoading ? <Spinner size={12} color="#5b6abf" label="" /> : '새로고침'}</button>
            </div>
            <div style={{ flex: 1 }}>
              <label style={c.label}>점검 프레임워크</label>
              <select value={framework} onChange={e => setFramework(e.target.value)} style={c.select}>
                {FRAMEWORKS.map(f => <option key={f.value} value={f.value}>{f.label}</option>)}
              </select>
            </div>
          </div>

          {/* 계정별 고객사명 입력 */}
          {!isExternal && accountIds.length > 0 && (
            <div style={{ marginBottom: 12, padding: 12, background: '#fafafa', borderRadius: 6 }}>
              <label style={{ ...c.label, marginBottom: 8 }}>계정별 고객사 명 <span style={{ fontWeight: 400, color: '#999' }}>(미입력 시 계정명 사용)</span></label>
              {accountIds.map(id => {
                const acc = accounts.find(a => a.id === id)
                return (
                  <div key={id} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                    <span style={{ fontSize: 12, color: '#666', minWidth: 180 }}>{acc?.name || id} ({id})</span>
                    <input
                      value={customerNames[id] || ''}
                      onChange={e => setCustomerNames(prev => ({ ...prev, [id]: e.target.value }))}
                      placeholder={acc?.name || id}
                      style={{ ...c.input, flex: 1 }}
                    />
                  </div>
                )
              })}
            </div>
          )}

          <div style={c.toggleRow} onClick={() => setShowRoleConfig(!showRoleConfig)}>
            ⚙️ 역할 설정 (선택사항) <span style={{ marginLeft: 4 }}>{showRoleConfig ? '▼' : '▶'}</span>
          </div>
          {showRoleConfig && (
            <div style={c.rolePanel}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div><label style={c.label}>Role 이름</label><input value={roleName} onChange={e => setRoleName(e.target.value)} style={c.input} /><small style={{ color: '#999', fontSize: 11 }}>기본: SaltwareCrossAccount</small></div>
                <div><label style={c.label}>External ID</label><input value={externalId} onChange={e => setExternalId(e.target.value)} style={c.input} /><small style={{ color: '#999', fontSize: 11 }}>기본: REDACTED_EXTERNAL_ID</small></div>
              </div>
            </div>
          )}

          <div style={{ marginTop: 12, padding: 12, background: '#fafafa', borderRadius: 6 }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', fontSize: 13, fontWeight: 500 }}>
              <input type="checkbox" checked={isExternal} onChange={e => setIsExternal(e.target.checked)} /> 외부 계정 직접 입력
            </label>
            {isExternal && (
              <div style={{ marginTop: 12, padding: 16, background: '#eef4ff', border: '1px solid #c5d5f0', borderRadius: 6 }}>
                <h4 style={{ color: '#1976D2', marginBottom: 8, fontSize: 14 }}>📥 외부 계정 설정 가이드</h4>
                <p style={{ color: '#555', fontSize: 12, marginBottom: 12 }}>외부 계정에서 아래 CloudFormation 템플릿을 실행하여 SaltwareCrossAccount Role을 생성하세요.</p>
                <button type="button" onClick={() => downloadCfnTemplate(roleName, externalId)} style={{ width: '100%', padding: '10px 16px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 13, fontWeight: 500, cursor: 'pointer', marginBottom: 12 }}>
                  ☁️ CloudFormation 템플릿 다운로드
                </button>
                <div style={{ background: '#fff', borderLeft: '3px solid #5b6abf', padding: 12, borderRadius: 4, marginBottom: 12, fontSize: 12, lineHeight: 1.8 }}>
                  <strong style={{ color: '#1976D2' }}>설정 단계:</strong>
                  <ol style={{ marginLeft: 16, marginTop: 4 }}>
                    <li>위 버튼을 클릭하여 CloudFormation 템플릿 다운로드</li>
                    <li>외부 계정의 CloudFormation 콘솔에서 스택 생성</li>
                    <li>다운로드한 템플릿 업로드 및 스택 생성 (약 1분 소요)</li>
                    <li>아래 계정 ID 입력 후 스캔 시작</li>
                  </ol>
                </div>
                <div style={{ display: 'flex', gap: 10, alignItems: 'flex-end' }}>
                  <div style={{ flex: 1 }}><label style={c.label}>외부 계정 ID *</label><input value={extInput.id} onChange={e => setExtInput(p => ({ ...p, id: e.target.value.replace(/\D/g, '') }))} maxLength={12} placeholder="12자리" style={c.input} /></div>
                  <div style={{ flex: 1 }}><label style={c.label}>고객사 명</label><input value={extInput.name} onChange={e => setExtInput(p => ({ ...p, name: e.target.value }))} placeholder="외부고객사" style={c.input} /></div>
                  <button type="button" onClick={() => {
                    if (!/^\d{12}$/.test(extInput.id)) { notify('12자리 계정 ID를 입력해주세요.', 'error'); return }
                    if (extAccounts.find(a => a.id === extInput.id)) { notify('이미 추가된 계정입니다.', 'error'); return }
                    if (extAccounts.length >= 30) { notify('최대 30개까지 추가 가능합니다.', 'error'); return }
                    setExtAccounts(prev => [...prev, { id: extInput.id, name: extInput.name || `외부-${extInput.id}` }])
                    setExtInput({ id: '', name: '' })
                  }} style={{ ...c.smallBtn, marginTop: 0, whiteSpace: 'nowrap', padding: '8px 16px' }}>추가</button>
                </div>
                {extAccounts.length > 0 && (
                  <div style={{ marginTop: 10 }}>
                    <div style={{ fontSize: 12, color: '#666', marginBottom: 6 }}>추가된 외부 계정 ({extAccounts.length}개)</div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                      {extAccounts.map(a => (
                        <span key={a.id} style={{ display: 'inline-flex', alignItems: 'center', gap: 4, padding: '4px 10px', background: '#eef0fb', color: '#5b6abf', borderRadius: 12, fontSize: 12, fontWeight: 500 }}>
                          {a.name} ({a.id})
                          <button type="button" onClick={() => setExtAccounts(prev => prev.filter(x => x.id !== a.id))} style={{ background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 14, fontWeight: 700, padding: 0, lineHeight: 1 }}>×</button>
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          <button type="submit" disabled={submitting} style={{ ...c.primaryBtn, marginTop: 16, ...(submitting ? { opacity: 0.6 } : {}) }}>
            {submitting ? '시작 중...' : isExternal ? (extAccounts.length > 1 ? `${extAccounts.length}개 외부 계정 점검 시작` : '점검 시작') : accountIds.length > 1 ? `${accountIds.length}개 계정 점검 시작` : '점검 시작'}
          </button>
        </form>
      </div>

      {/* 점검 진행 상태 */}
      {scanJobs.length > 0 && (
        <div style={{ ...c.card, marginTop: 20 }}>
          <div style={{ ...c.cardHeader, justifyContent: 'space-between' }}>
            <h3 style={c.cardTitle}>점검 진행 상태 ({activeJobs.length}개 진행 중 / {scanJobs.length}개)</h3>
            {scanJobs.length > activeJobs.length && (
              <button onClick={clearFinishedJobs} style={c.smallBtn}>완료 항목 정리</button>
            )}
          </div>
          <div style={{ padding: 16 }}>
            {scanJobs.map(job => {
              const isActive = ['PENDING','STARTING','RUNNING'].includes(job.status)
              return (
                <div key={job.jobId} style={{ padding: 14, marginBottom: 10, background: isActive ? '#f8f9ff' : '#fafafa', border: `1px solid ${isActive ? '#d0d5f0' : '#eee'}`, borderRadius: 6 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                    <div>
                      <span style={{ fontWeight: 600, fontSize: 13 }}>{job.accountName || job.accountId}</span>
                      <span style={{ color: '#999', fontSize: 12, marginLeft: 8 }}>({job.accountId})</span>
                      {job.jobId && <SourceTag jobId={job.jobId} />}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <StatusBadge status={job.status} />
                      {isActive && <button style={{ ...c.smallBtn, background: '#e74c3c', color: '#fff', marginTop: 0, padding: '4px 10px' }} onClick={() => handleTerminate(job.jobId)}>중단</button>}
                    </div>
                  </div>
                  {isActive && job.status !== 'QUEUED' && <ProgressBar percent={job.progress || 0} />}
                  {job.status === 'QUEUED' && (
                    <div style={{ padding: '6px 10px', background: '#f5f3ff', border: '1px solid #e0dbfa', borderRadius: 4, fontSize: 12, color: '#5b21b6' }}>
                      ⏳ 대기열에서 순서를 기다리고 있습니다. 리소스가 확보되면 자동으로 시작됩니다.
                    </div>
                  )}
                  <div style={{ fontSize: 12, color: '#666', marginTop: 4 }}>{job.stepText || ''}</div>
                  {job.status === 'COMPLETED' && job.resultFiles?.length > 0 && (
                    <div style={{ marginTop: 8 }}>
                      <FileList files={filterFiles(job.resultFiles, job.framework)} />
                    </div>
                  )}
                  {job.status === 'FAILED' && (
                    <div style={{ marginTop: 6, padding: '6px 10px', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 4, color: '#dc2626', fontSize: 12 }}>{job.message || job.errorMessage || '원인 정보 없음'}</div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* 히스토리 */}
      <div style={{ ...c.card, marginTop: 20 }}>
        <div style={{ ...c.cardHeader, justifyContent: 'space-between' }}>
          <h3 style={c.cardTitle}>최근 작업 히스토리</h3>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            {auth.isAdmin && selectedJobIds.length > 0 && (
              <button style={{ padding: '6px 14px', background: '#e74c3c', color: '#fff', border: 'none', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }} onClick={handleBulkDelete}>
                선택 삭제 ({selectedJobIds.length})
              </button>
            )}
            <select value={daysFilter} onChange={e => setDaysFilter(e.target.value)} style={c.miniSelect}>
              <option value="1">1일</option><option value="7">7일</option><option value="30">30일</option><option value="0">전체</option>
            </select>
            {auth.isAdmin && (
              <>
                <button style={{ ...c.tabBtn, ...(viewMode === 'my-jobs' ? c.tabBtnActive : {}) }} onClick={() => setViewMode('my-jobs')}>내 작업</button>
                <button style={{ ...c.tabBtn, ...(viewMode === 'all-jobs' ? c.tabBtnActive : {}) }} onClick={() => setViewMode('all-jobs')}>전체</button>
              </>
            )}
          </div>
        </div>
        <div style={{ overflowX: 'auto' }}>
          <table style={c.table}>
            <thead><tr>
              {auth.isAdmin && <th style={c.th}><input type="checkbox" checked={pagedHistory.length > 0 && pagedHistory.every(h => selectedJobIds.includes(h.jobId))} onChange={toggleSelectAll} style={{ cursor: 'pointer' }} /></th>}
              <th style={c.th}>Job ID</th><th style={c.th}>계정</th><th style={c.th}>프레임워크</th>
              {viewMode === 'all-jobs' && <th style={c.th}>사용자</th>}
              <th style={c.th}>상태</th><th style={c.th}>시작 시간</th><th style={c.th}>액션</th>
            </tr></thead>
            <tbody>
              {history.length === 0 ? (
                <tr><td colSpan={(viewMode === 'all-jobs' ? 7 : 6) + (auth.isAdmin ? 1 : 0)} style={{ textAlign: 'center', padding: 40, color: '#aaa', fontSize: 13 }}>작업 내역이 없습니다.</td></tr>
              ) : pagedHistory.map(item => (
                <tr key={item.jobId} style={c.tr}>
                  {auth.isAdmin && <td style={c.td}><input type="checkbox" checked={selectedJobIds.includes(item.jobId)} onChange={() => toggleSelectJob(item.jobId)} style={{ cursor: 'pointer' }} /></td>}
                  <td style={c.td}><span style={{ fontSize: 12 }}>{item.jobId}</span></td>
                  <td style={c.td}>{item.accountId}</td>
                  <td style={c.td}><span style={{ fontSize: 12 }}>{getFrameworkDisplayName(item.framework)}</span></td>
                  {viewMode === 'all-jobs' && <td style={c.td}>{item.username}</td>}
                  <td style={c.td}>
                    <StatusBadge status={item.status} />
                    {item.status === 'FAILED' && item.message && (
                      <div style={{ fontSize: 11, color: '#e74c3c', marginTop: 4 }}>{item.message}</div>
                    )}
                  </td>
                  <td style={c.td}><span style={{ fontSize: 12 }}>{new Date(item.startTime).toLocaleString('ko-KR')}</span></td>
                  <td style={c.td}>
                    <button style={c.linkBtn} onClick={() => openDetail(item)}>상세</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {history.length > HISTORY_PAGE_SIZE && (
          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 8, padding: '14px 0' }}>
            <button onClick={() => setHistoryPage(p => Math.max(1, p - 1))} disabled={historyPageSafe <= 1} style={{ padding: '4px 12px', border: '1px solid #ddd', borderRadius: 4, background: '#fff', cursor: historyPageSafe <= 1 ? 'default' : 'pointer', fontSize: 12, opacity: historyPageSafe <= 1 ? 0.5 : 1 }}>이전</button>
            <span style={{ fontSize: 12, color: '#666' }}>{historyPageSafe} / {historyTotalPages}</span>
            <button onClick={() => setHistoryPage(p => Math.min(historyTotalPages, p + 1))} disabled={historyPageSafe >= historyTotalPages} style={{ padding: '4px 12px', border: '1px solid #ddd', borderRadius: 4, background: '#fff', cursor: historyPageSafe >= historyTotalPages ? 'default' : 'pointer', fontSize: 12, opacity: historyPageSafe >= historyTotalPages ? 0.5 : 1 }}>다음</button>
          </div>
        )}
      </div>

      <Modal open={!!detailModal} onClose={() => setDetailModal(null)} title="작업 상세보기">
        {detailModal && (
          <div>
            {[['Job ID', detailModal.jobId],['계정', detailModal.accountId],['고객사', detailModal.customerName||'-'],['프레임워크', getFrameworkDisplayName(detailModal.framework)],['시작', new Date(detailModal.startTime).toLocaleString('ko-KR')],['소요 시간', formatDuration(detailModal.startTime, isJobFinished(detailModal.status) ? detailModal.timestamp : null)]].map(([l,v]) => (
              <div key={l} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #f0f0f0', fontSize: 13 }}>
                <span style={{ fontWeight: 500, color: '#555' }}>{l}</span><span>{v}</span>
              </div>
            ))}
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', fontSize: 13 }}>
              <span style={{ fontWeight: 500, color: '#555' }}>상태</span><StatusBadge status={detailModal.status} />
            </div>
            {detailModal.status === 'FAILED' && (
              <div style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0', fontSize: 13 }}>
                <span style={{ fontWeight: 500, color: '#555' }}>실패 원인</span>
                <div style={{ marginTop: 6, padding: '8px 12px', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 4, color: '#dc2626', fontSize: 12 }}>{detailModal.message || '원인 정보 없음'}</div>
              </div>
            )}
            {detailModal.status === 'COMPLETED' && modalFiles.length > 0 && (
              <div style={{ marginTop: 16 }}><h4 style={{ fontSize: 14, marginBottom: 8 }}>다운로드</h4><FileList files={filterFiles(modalFiles, detailModal.framework)} /></div>
            )}
          </div>
        )}
      </Modal>
    </Layout>
  )
}

function timeAgo(ts) {
  const diff = Date.now() - new Date(ts).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '방금 전'
  if (mins < 60) return `${mins}분 전`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}시간 전`
  const days = Math.floor(hours / 24)
  return `${days}일 전`
}

function jobSourceTag(jobId) {
  if (!jobId) return ''
  if (jobId.includes('-scheduler-')) return '스케줄'
  if (jobId.includes('-request-')) return '신청'
  return '대시보드'
}

function SourceTag({ jobId }) {
  const label = jobSourceTag(jobId)
  if (!label) return null
  const colors = {
    '스케줄': { c: '#0369a1', bg: '#e0f2fe' },
    '신청': { c: '#b45309', bg: '#fef3c7' },
    '대시보드': { c: '#5b6abf', bg: '#eef0fb' },
  }
  const st = colors[label] || colors['대시보드']
  return <span style={{ marginLeft: 8, fontSize: 10, fontWeight: 600, color: st.c, background: st.bg, borderRadius: 4, padding: '1px 6px' }}>{label}</span>
}

function FileList({ files }) {
  if (!files?.length) return <p style={{ color: '#999', fontSize: 13 }}>파일 없음</p>
  return files.map((f, i) => (
    <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 12px', background: '#fafafa', border: '1px solid #eee', borderRadius: 4, marginBottom: 6, fontSize: 13 }}>
      <span style={{ display: 'flex', alignItems: 'center', gap: 8, minWidth: 0 }}>
        <a href={f.downloadUrl || f.url} target="_blank" rel="noreferrer" style={{ color: '#5b6abf', fontWeight: 500, textDecoration: 'none', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.fileName}</a>
        {f.size != null && <span style={{ color: '#999', fontSize: 11, flexShrink: 0 }}>({formatBytes(f.size)})</span>}
      </span>
      <a href={f.downloadUrl || f.url} download={f.fileName} style={{ padding: '4px 10px', background: '#5b6abf', color: '#fff', borderRadius: 3, fontSize: 11, textDecoration: 'none', flexShrink: 0, marginLeft: 8 }}>다운로드</a>
    </div>
  ))
}

const c = {
  kpiCard: { background: '#fff', border: '1px solid #e8e8ec', borderRadius: 8, padding: '16px 20px', display: 'flex', alignItems: 'center', gap: 14 },
  kpiIcon: { fontSize: 24, width: 44, height: 44, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f4f4f8', borderRadius: 8 },
  kpiLabel: { fontSize: 11, color: '#999', marginBottom: 4 },
  kpiValue: { fontSize: 22, fontWeight: 700, color: '#333', lineHeight: 1 },
  kpiUnit: { fontSize: 12, fontWeight: 500, color: '#999', marginLeft: 2 },
  card: { background: '#fff', borderRadius: 8, border: '1px solid #e8e8ec', overflow: 'hidden' },
  cardHeader: { padding: '14px 20px', borderBottom: '1px solid #f0f0f4', display: 'flex', alignItems: 'center' },
  cardTitle: { margin: 0, fontSize: 14, fontWeight: 600, color: '#333' },
  formRow: { display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 12 },
  label: { display: 'block', marginBottom: 4, fontSize: 12, fontWeight: 500, color: '#555' },
  input: { width: '100%', padding: '8px 10px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, outline: 'none', background: '#fff' },
  select: { width: '100%', padding: '8px 10px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, background: '#fff', cursor: 'pointer' },
  smallBtn: { padding: '6px 12px', background: '#f0f0f4', color: '#555', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, cursor: 'pointer', marginTop: 6 },
  primaryBtn: { padding: '10px 24px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 14, fontWeight: 500, cursor: 'pointer' },
  toggleRow: { cursor: 'pointer', fontSize: 13, color: '#666', padding: '10px 12px', background: '#fafafa', borderRadius: 4, marginTop: 8, fontWeight: 500 },
  rolePanel: { padding: 14, background: '#fffbeb', border: '1px solid #f0d060', borderRadius: 6, marginTop: 8 },
  infoRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '6px 0' },
  infoLabel: { fontSize: 12, fontWeight: 500, color: '#888' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { padding: '10px 12px', textAlign: 'center', borderBottom: '2px solid #eee', background: '#fafafa', fontSize: 12, fontWeight: 600, color: '#666' },
  td: { padding: '10px 12px', textAlign: 'center', borderBottom: '1px solid #f0f0f0', fontSize: 13 },
  tr: { transition: 'background 0.15s' },
  linkBtn: { background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 12, fontWeight: 500, textDecoration: 'underline' },
  miniSelect: { padding: '5px 8px', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, background: '#fff' },
  tabBtn: { padding: '5px 12px', border: '1px solid #ddd', background: '#fff', color: '#666', fontSize: 12, cursor: 'pointer', borderRadius: 4 },
  tabBtnActive: { background: '#5b6abf', color: '#fff', borderColor: '#5b6abf' },
}
