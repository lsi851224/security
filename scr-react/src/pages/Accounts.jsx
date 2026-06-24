import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout'
import StatusBadge from '../components/StatusBadge'
import Modal from '../components/Modal'
import Notification from '../components/Notification'
import { loadAccounts as apiLoadAccounts, loadJobs, getResults as apiGetResults, getAccountScanSummary, compareScan, getExceptions, uploadExceptions, deleteException, deleteJob as apiDeleteJob } from '../services/api'
import { getFrameworkDisplayName } from '../services/config'
import Spinner from '../components/Spinner'
import { formatDuration, isJobFinished, formatBytes } from '../utils/duration'
import { useAuth } from '../contexts/AuthContext'

export default function Accounts() {
  const auth = useAuth()
  const [accounts, setAccounts] = useState([])
  const [jobs, setJobs] = useState([])
  const [search, setSearch] = useState('')
  const [selectedAccount, setSelectedAccount] = useState(null)
  const [summaries, setSummaries] = useState([])
  const [detailModal, setDetailModal] = useState(null)
  const [modalFiles, setModalFiles] = useState([])
  const [notification, setNotification] = useState(null)
  const [loading, setLoading] = useState(true)
  const [compareSelected, setCompareSelected] = useState([])
  const [compareResult, setCompareResult] = useState(null)
  const [comparing, setComparing] = useState(false)
  const [noCompareData, setNoCompareData] = useState(false)
  const [compareCollapsed, setCompareCollapsed] = useState(false)
  const [customCompare, setCustomCompare] = useState(false)
  const [cmpOld, setCmpOld] = useState('')
  const [cmpNew, setCmpNew] = useState('')
  const [showNewScope, setShowNewScope] = useState(false)
  const [showRemovedScope, setShowRemovedScope] = useState(false)
  const [sortKey, setSortKey] = useState('lastTime')
  const [sortDir, setSortDir] = useState('desc')
  const [exceptions, setExceptions] = useState([])
  const [exceptionsLoading, setExceptionsLoading] = useState(false)
  const [deleteSelected, setDeleteSelected] = useState([])
  const [deleteMode, setDeleteMode] = useState(false)
  const [jobPage, setJobPage] = useState(1)
  const JOB_PAGE_SIZE = 10

  const notify = useCallback((msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() }), [])

  const handleDeleteJob = async (j) => {
    if (!confirm(`점검 이력을 삭제하시겠습니까?\n\nJob ID: ${j.jobId}\n\n관련 결과 파일과 기록이 모두 삭제되며 복구할 수 없습니다.`)) return
    try {
      await apiDeleteJob(j.jobId, j.username, true)
      notify('점검 이력이 삭제되었습니다.', 'success')
      // jobs 목록에서 즉시 제거 + summaries 재로드
      setJobs(prev => prev.filter(x => x.jobId !== j.jobId))
      if (selectedAccount) {
        getAccountScanSummary(selectedAccount.id).then(r => setSummaries(r?.summaries || [])).catch(() => {})
      }
    } catch (e) {
      notify(`삭제 실패: ${e.message}`, 'error')
    }
  }

  const toggleDeleteSelect = (jobId) => {
    setDeleteSelected(prev => prev.includes(jobId) ? prev.filter(id => id !== jobId) : [...prev, jobId])
  }

  const toggleDeleteSelectAll = () => {
    const pageIds = pagedJobs.map(j => j.jobId)
    const allSelected = pageIds.length > 0 && pageIds.every(id => deleteSelected.includes(id))
    if (allSelected) setDeleteSelected(prev => prev.filter(id => !pageIds.includes(id)))
    else setDeleteSelected(prev => [...new Set([...prev, ...pageIds])])
  }

  const handleBulkDeleteJobs = async () => {
    if (deleteSelected.length === 0) return
    if (!confirm(`선택한 ${deleteSelected.length}건의 점검 이력을 삭제하시겠습니까?\n\n관련 결과 파일과 기록이 모두 삭제되며 복구할 수 없습니다.`)) return
    const targets = jobs.filter(x => deleteSelected.includes(x.jobId))
    let ok = 0, fail = 0
    for (const j of targets) {
      try { await apiDeleteJob(j.jobId, j.username, true); ok++ } catch { fail++ }
    }
    notify(`${ok}건 삭제 완료${fail ? `, ${fail}건 실패` : ''}`, fail ? 'error' : 'success')
    setJobs(prev => prev.filter(x => !deleteSelected.includes(x.jobId)))
    setDeleteSelected([])
    if (selectedAccount) {
      getAccountScanSummary(selectedAccount.id).then(r => setSummaries(r?.summaries || [])).catch(() => {})
    }
  }

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const [accs, jobRes] = await Promise.all([
          apiLoadAccounts(),
          loadJobs({ days: 0, all: true }).catch(() => ({ jobs: [] }))
        ])
        setAccounts(accs || [])
        setJobs(jobRes?.jobs || [])
      } catch (e) { notify('데이터 로드 실패', 'error') }
      finally { setLoading(false) }
    }
    load()
  }, [notify])

  // 계정 선택 시 요약 데이터 + 예외 목록 로드
  useEffect(() => {
    if (!selectedAccount) { setSummaries([]); setExceptions([]); return }
    setCompareResult(null); setCompareSelected([]); setNoCompareData(false); setCompareCollapsed(false)
    setDeleteMode(false); setDeleteSelected([])
    setJobPage(1); setCustomCompare(false); setCmpOld(''); setCmpNew('')
    getAccountScanSummary(selectedAccount.id)
      .then(r => setSummaries(r?.summaries || []))
      .catch(() => setSummaries([]))
    getExceptions(selectedAccount.id)
      .then(r => setExceptions(r?.exceptions || []))
      .catch(() => setExceptions([]))
  }, [selectedAccount])

  // summaries 로드 시 최근 2건 자동 비교 (직전 대비 최근)
  // 정상 완료(passRate 존재)된 점검만 대상. 에러/중단 점검은 scan-summary에 기록되지
  // 않으므로 기본적으로 제외되지만, 방어적으로 유효 summary만 필터링해 비교한다.
  // 직전 점검의 비교 데이터가 없으면 그 이전 정상 점검과 비교한다(runAutoCompare).
  useEffect(() => {
    if (customCompare) return
    const valid = summaries.filter(s => s && s.jobId && s.passRate != null && s.passRate !== '')
    if (valid.length >= 2) {
      runAutoCompare(valid)
    } else {
      setCompareResult(null)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [summaries])

  // 점검 이력 있는 계정만
  const accountMap = {}
  for (const j of jobs) {
    if (!j.accountId) continue
    if (!accountMap[j.accountId]) {
      const acc = accounts.find(a => a.id === j.accountId)
      accountMap[j.accountId] = { id: j.accountId, name: acc?.name || j.accountId, email: acc?.email || '-', jobs: [] }
    }
    accountMap[j.accountId].jobs.push(j)
  }
  const accountStats = Object.values(accountMap).map(a => ({
    ...a, jobCount: a.jobs.length, lastStatus: a.jobs[0]?.status || '-',
    lastTime: a.jobs[0]?.startTime || a.jobs[0]?.timestamp || null, customerName: a.jobs[0]?.customerName || '-',
  }))
  const sorted = [...accountStats].sort((a, b) => {
    let va = a[sortKey], vb = b[sortKey]
    if (sortKey === 'jobCount') { va = va || 0; vb = vb || 0; return sortDir === 'asc' ? va - vb : vb - va }
    va = va || ''; vb = vb || ''
    return sortDir === 'asc' ? va.localeCompare(vb) : vb.localeCompare(va)
  })
  const filtered = sorted.filter(a => { const t = search.toLowerCase(); return !t || a.id.includes(t) || a.name.toLowerCase().includes(t) || a.email.toLowerCase().includes(t) })

  const toggleSort = (key) => {
    if (sortKey === key) setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    else { setSortKey(key); setSortDir('desc') }
  }
  const sortIcon = (key) => sortKey === key ? (sortDir === 'asc' ? ' ▲' : ' ▼') : ''

  const selectedJobs = selectedAccount ? jobs.filter(j => j.accountId === selectedAccount.id) : []
  const jobTotalPages = Math.max(1, Math.ceil(selectedJobs.length / JOB_PAGE_SIZE))
  const jobPageSafe = Math.min(jobPage, jobTotalPages)
  const pagedJobs = selectedJobs.slice((jobPageSafe - 1) * JOB_PAGE_SIZE, jobPageSafe * JOB_PAGE_SIZE)

  const toggleCompare = (jobId) => {
    setCompareSelected(prev => {
      if (prev.includes(jobId)) return prev.filter(id => id !== jobId)
      if (prev.length >= 2) return [prev[1], jobId]
      return [...prev, jobId]
    })
  }

  // 두 jobId를 비교 (oldJobId, newJobId). 시간순 정렬은 호출 측에서 처리
  const runCompare = useCallback(async (oldJobId, newJobId) => {
    if (!oldJobId || !newJobId || oldJobId === newJobId) return
    setComparing(true)
    try {
      const result = await compareScan(oldJobId, newJobId)
      setCompareResult(result)
      setShowNewScope(false)
      setShowRemovedScope(false)
    } catch (e) {
      const msg = e.message || ''
      if (msg.includes('404') || msg.includes('not found') || msg.includes('Summary file')) {
        notify('비교 데이터가 존재하지 않습니다. (S3 결과 파일이 삭제되었을 수 있습니다)', 'error')
      } else {
        notify(`비교 실패: ${msg}`, 'error')
      }
      setCompareResult(null)
    } finally {
      setComparing(false)
    }
  }, [notify])

  // 자동 비교: 최신 정상 점검 기준으로, 직전부터 차례로 이전 점검과 비교 시도.
  // 비교 데이터(S3 결과)가 없는 점검은 건너뛰고 그 이전 정상 점검을 사용한다.
  const runAutoCompare = useCallback(async (validList) => {
    if (!validList || validList.length < 2) { setCompareResult(null); setNoCompareData(false); return }
    const newJob = validList[0].jobId
    setComparing(true)
    setNoCompareData(false)
    try {
      for (let i = 1; i < validList.length; i++) {
        const oldJob = validList[i].jobId
        if (oldJob === newJob) continue
        try {
          const result = await compareScan(oldJob, newJob)
          setCompareResult(result)
          setNoCompareData(false)
          setShowNewScope(false)
          setShowRemovedScope(false)
          return
        } catch (e) {
          const msg = e.message || ''
          // 결과 파일 없음 → 다음으로 더 이전 점검과 비교 시도
          if (msg.includes('404') || msg.includes('not found') || msg.includes('Summary file')) {
            continue
          }
          throw e
        }
      }
      // 비교 가능한 이전 점검을 찾지 못함 (S3 결과 파일이 모두 만료/삭제됨)
      setCompareResult(null)
      setNoCompareData(true)
    } catch (e) {
      notify(`비교 실패: ${e.message || ''}`, 'error')
      setCompareResult(null)
      setNoCompareData(false)
    } finally {
      setComparing(false)
    }
  }, [notify])

  const handleCompare = async () => {
    if (compareSelected.length !== 2) { notify('비교할 점검 2건을 선택해주세요.', 'error'); return }
    const sorted = [...compareSelected].sort()
    setComparing(true)
    try {
      const result = await compareScan(sorted[0], sorted[1])
      setCompareResult(result)
      setShowNewScope(false)
      setShowRemovedScope(false)
    } catch (e) {
      const msg = e.message || ''
      if (msg.includes('404') || msg.includes('not found') || msg.includes('Summary file')) {
        notify('비교 데이터가 존재하지 않습니다. (S3 결과 파일이 삭제되었을 수 있습니다)', 'error')
        setCompareSelected([])
      } else {
        notify('비교 실패: ' + msg, 'error')
      }
    }
    finally { setComparing(false) }
  }

  const openDetail = async (item) => {
    setDetailModal(item); setModalFiles([])
    if (item.status === 'COMPLETED') {
      try {
        const r = await apiGetResults(item.jobId)
        setModalFiles(r?.jobs?.[0]?.resultFiles || r?.resultFiles || [])
      } catch {
        setModalFiles([])
      }
    }
  }

  const filterFiles = (files, fw) => {
    if (!files?.length) return []
    if (fw === 'kisa_isms_p_2023_korean_aws_custom') return files.filter(f => {
      const n = f.fileName || ''
      return (n.includes('report') && n.endsWith('.html')) || (n.includes('scr-details') && n.endsWith('.zip'))
    })
    return files.filter(f => { const n = f.fileName || ''; return !n.includes('prowler-summary') && !n.includes('customer_info') && !n.includes('report-') && (n.endsWith('.html') || n.endsWith('.csv') || n.endsWith('.json') || n.endsWith('.zip')) })
  }

  // 계정 상세 뷰
  if (selectedAccount) {
    const latest = summaries[0]
    const hasSummary = summaries.length > 0
    const hasMultiple = summaries.length >= 2
    let severity = {}
    if (latest?.bySeverity) {
      try { severity = typeof latest.bySeverity === 'string' ? JSON.parse(latest.bySeverity) : latest.bySeverity } catch {}
    }
    const sevOrder = ['critical', 'high', 'medium', 'low']
    const totalChecks = latest?.totalChecks || 0
    const passRate = latest?.passRate ? parseFloat(latest.passRate) : null

    // 추이 데이터 (최대 30개)
    const trendData = [...summaries].reverse().slice(-30)

    return (
      <Layout title="Accounts">
        {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

        <button onClick={() => setSelectedAccount(null)} style={s.backBtn}>← 계정 목록</button>
        <h2 style={{ fontSize: 16, color: '#333', margin: '8px 0 20px' }}>{selectedAccount.name} ({selectedAccount.id})</h2>

        {/* 1행: 총 점검 | 최근 상태 | 점검 항목 */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16, marginBottom: 16 }}>
          <KpiCard label="총 점검" value={`${selectedJobs.length}회`} />
          <KpiCard label="최근 상태" value={selectedJobs[0] ? <StatusBadge status={selectedJobs[0].status} /> : '-'} />
          {hasSummary ? <KpiCard label="점검 항목" value={`${totalChecks}개`} /> : <div />}
        </div>

        {/* 2행: 심각도 분포 (좌) | 준수율 + 위반 (우) */}
        {hasSummary && Object.keys(severity).length > 0 && (
          <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>
            <div style={s.card}>
              <div style={s.cardHeader}><h3 style={s.cardTitle}>심각도 분포</h3></div>
              <div style={{ padding: 20 }}>
                {sevOrder.map(sev => {
                  const d = severity[sev] || severity[sev.charAt(0).toUpperCase() + sev.slice(1)]
                  if (!d) return null
                  const maxFailed = Math.max(...sevOrder.map(sv => { const dd = severity[sv] || severity[sv.charAt(0).toUpperCase() + sv.slice(1)]; return dd?.failed || 0 }), 1)
                  const pct = (d.failed / maxFailed) * 100
                  const colors = { critical: '#e74c3c', high: '#e67e22', medium: '#f1c40f', low: '#3498db' }
                  return (
                    <div key={sev} style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 14 }}>
                      <span style={{ width: 60, fontSize: 12, fontWeight: 600, color: colors[sev], textTransform: 'capitalize' }}>{sev}</span>
                      <div style={{ flex: 1, height: 18, background: '#f0f0f0', borderRadius: 9, overflow: 'hidden' }}>
                        <div style={{ width: `${Math.max(pct, 2)}%`, height: '100%', background: colors[sev], borderRadius: 9 }} />
                      </div>
                      <span style={{ width: 80, fontSize: 12, color: '#666', textAlign: 'right' }}>{d.failed}건 위반</span>
                    </div>
                  )
                })}
              </div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              {passRate !== null && <KpiCard label="준수율" value={`${passRate}%`} color="#27ae60" large />}
              <KpiCard label="위반 항목" value={`${latest.failedChecks || 0}건`} color="#e74c3c" large />
            </div>
          </div>
        )}

        {/* 준수율 추이 */}
        {hasMultiple && (
          <div style={{ ...s.card, marginTop: 16 }}>
            <div style={s.cardHeader}><h3 style={s.cardTitle}>준수율 추이</h3></div>
            <div style={{ padding: '20px 20px 10px' }}>
              <LineChart data={trendData} />
            </div>
          </div>
        )}

        {/* 점검 이력 */}
        <div style={{ ...s.card, marginTop: 16 }}>
          <div style={{ ...s.cardHeader, justifyContent: 'space-between' }}>
            <h3 style={s.cardTitle}>점검 이력</h3>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
              {deleteMode ? (
                <>
                  {deleteSelected.length > 0 && (
                    <button onClick={handleBulkDeleteJobs} style={{ padding: '6px 14px', background: '#e74c3c', color: '#fff', border: 'none', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}>
                      선택 삭제 ({deleteSelected.length})
                    </button>
                  )}
                  <button onClick={() => { setDeleteMode(false); setDeleteSelected([]) }} style={{ padding: '6px 14px', background: '#f0f0f4', color: '#555', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}>
                    삭제 취소
                  </button>
                </>
              ) : (
                auth.isAdmin && (
                  <button onClick={() => { setDeleteMode(true) }} style={{ padding: '6px 14px', background: '#fff', color: '#e74c3c', border: '1px solid #e74c3c', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}>
                    🗑 삭제 모드
                  </button>
                )
              )}
            </div>
          </div>
          <div style={{ overflowX: 'auto' }}>
            <table style={s.table}>
              <thead><tr>
                {deleteMode && <th style={s.th}><input type="checkbox" checked={pagedJobs.length > 0 && pagedJobs.every(j => deleteSelected.includes(j.jobId))} onChange={toggleDeleteSelectAll} style={{ cursor: 'pointer', accentColor: '#e74c3c' }} title="전체 선택" /></th>}
                <th style={s.th}>Job ID</th><th style={s.th}>프레임워크</th><th style={s.th}>고객사</th><th style={s.th}>상태</th><th style={s.th}>점검 일시</th><th style={s.th}>보고서</th>
              </tr></thead>
              <tbody>
                {selectedJobs.length === 0 ? (
                  <tr><td colSpan={deleteMode ? 7 : 6} style={{ textAlign: 'center', padding: 40, color: '#aaa', fontSize: 13 }}>점검 이력이 없습니다.</td></tr>
                ) : pagedJobs.map(j => (
                  <tr key={j.jobId} style={{ background: deleteMode && deleteSelected.includes(j.jobId) ? '#fdeaea' : 'transparent' }}>
                    {deleteMode && (
                      <td style={s.td}>
                        <input type="checkbox" checked={deleteSelected.includes(j.jobId)} onChange={() => toggleDeleteSelect(j.jobId)} style={{ cursor: 'pointer', accentColor: '#e74c3c' }} />
                      </td>
                    )}
                    <td style={s.td}><span style={{ fontSize: 12 }}>{j.jobId}</span></td>
                    <td style={s.td}><span style={{ fontSize: 12 }}>{getFrameworkDisplayName(j.framework)}</span></td>
                    <td style={s.td}>{j.customerName || '-'}</td>
                    <td style={s.td}>
                      <StatusBadge status={j.status} />
                      {j.status === 'FAILED' && j.message && (
                        <div style={{ fontSize: 11, color: '#e74c3c', marginTop: 4 }}>{j.message}</div>
                      )}
                    </td>
                    <td style={s.td}><span style={{ fontSize: 12 }}>{j.startTime ? new Date(j.startTime).toLocaleString('ko-KR') : '-'}</span></td>
                    <td style={s.td}>{j.status === 'COMPLETED' ? <button style={s.linkBtn} onClick={() => openDetail(j)}>보기</button> : '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {selectedJobs.length > JOB_PAGE_SIZE && (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 8, padding: '14px 0' }}>
              <button onClick={() => setJobPage(p => Math.max(1, p - 1))} disabled={jobPageSafe <= 1} style={{ padding: '4px 12px', border: '1px solid #ddd', borderRadius: 4, background: '#fff', cursor: jobPageSafe <= 1 ? 'default' : 'pointer', fontSize: 12, opacity: jobPageSafe <= 1 ? 0.5 : 1 }}>이전</button>
              <span style={{ fontSize: 12, color: '#666' }}>{jobPageSafe} / {jobTotalPages}</span>
              <button onClick={() => setJobPage(p => Math.min(jobTotalPages, p + 1))} disabled={jobPageSafe >= jobTotalPages} style={{ padding: '4px 12px', border: '1px solid #ddd', borderRadius: 4, background: '#fff', cursor: jobPageSafe >= jobTotalPages ? 'default' : 'pointer', fontSize: 12, opacity: jobPageSafe >= jobTotalPages ? 0.5 : 1 }}>다음</button>
            </div>
          )}
        </div>

        {/* 비교 결과 */}
        {noCompareData && !compareResult && summaries.length >= 2 && (
          <div style={{ ...s.card, marginTop: 16 }}>
            <div style={{ ...s.cardHeader }}>
              <h3 style={s.cardTitle}>점검 비교 결과</h3>
            </div>
            <div style={{ padding: 24, textAlign: 'center', color: '#999', fontSize: 13, lineHeight: 1.7 }}>
              비교할 이전 점검의 결과 데이터가 없습니다.<br />
              <span style={{ fontSize: 12, color: '#bbb' }}>이전 점검의 S3 결과 파일이 보관 기간이 지나 삭제되었을 수 있습니다. 다음 점검부터 비교가 표시됩니다.</span>
            </div>
          </div>
        )}
        {compareResult && (
          <div style={{ ...s.card, marginTop: 16 }}>
            <div style={{ ...s.cardHeader, justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
              <h3 style={s.cardTitle}>점검 비교 결과 {!customCompare && <span style={{ fontSize: 11, fontWeight: 400, color: '#999', marginLeft: 6 }}>(최근 2건 자동 비교)</span>}</h3>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                {summaries.length >= 2 && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12 }}>
                    <span style={{ color: '#999' }}>다른 점검과 비교:</span>
                    <select value={cmpOld || compareResult.jobIdOld} onChange={e => setCmpOld(e.target.value)} style={s.cmpSelect}>
                      {summaries.map(sm => (
                        <option key={sm.jobId} value={sm.jobId}>{cmpLabel(sm)}</option>
                      ))}
                    </select>
                    <span style={{ color: '#ccc' }}>→</span>
                    <select value={cmpNew || compareResult.jobIdNew} onChange={e => setCmpNew(e.target.value)} style={s.cmpSelect}>
                      {summaries.map(sm => (
                        <option key={sm.jobId} value={sm.jobId}>{cmpLabel(sm)}</option>
                      ))}
                    </select>
                    <button
                      onClick={() => {
                        const o = cmpOld || compareResult.jobIdOld
                        const n = cmpNew || compareResult.jobIdNew
                        if (o === n) { notify('서로 다른 두 점검을 선택해주세요.', 'error'); return }
                        setCustomCompare(true)
                        runCompare(o, n)
                      }}
                      style={{ padding: '5px 12px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}
                    >비교</button>
                    {customCompare && (
                      <button
                        onClick={() => {
                          setCustomCompare(false); setCmpOld(''); setCmpNew('')
                          const valid = summaries.filter(s => s && s.jobId && s.passRate != null && s.passRate !== '')
                          runAutoCompare(valid)
                        }}
                        style={{ padding: '5px 12px', background: '#fff', color: '#5b6abf', border: '1px solid #5b6abf', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}
                      >최근 2건</button>
                    )}
                  </div>
                )}
                <button onClick={() => setCompareCollapsed(v => !v)} title={compareCollapsed ? '펼치기' : '접기'} style={{ background: 'none', border: 'none', color: '#999', cursor: 'pointer', fontSize: 14 }}>{compareCollapsed ? '▼' : '▲'}</button>
              </div>
            </div>
            {!compareCollapsed && (
            <div style={{ padding: 20 }}>
              {/* 요약 비교 */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: 16, marginBottom: 20, textAlign: 'center' }}>
                <div>
                  <div style={{ fontSize: 11, color: '#999', marginBottom: 4 }}>이전 점검</div>
                  <div style={{ fontSize: 11, color: '#999' }}>{compareResult.jobIdOld.substring(0, 8)}</div>
                  <div style={{ fontSize: 22, fontWeight: 700, color: '#333', margin: '8px 0' }}>{compareResult.oldSummary.passRate}%</div>
                  <div style={{ fontSize: 12, color: '#e74c3c' }}>위반 {compareResult.oldSummary.failedChecks}건</div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', fontSize: 24, color: '#ccc' }}>→</div>
                <div>
                  <div style={{ fontSize: 11, color: '#999', marginBottom: 4 }}>최근 점검</div>
                  <div style={{ fontSize: 11, color: '#999' }}>{compareResult.jobIdNew.substring(0, 8)}</div>
                  <div style={{ fontSize: 22, fontWeight: 700, color: '#333', margin: '8px 0' }}>{compareResult.newSummary.passRate}%</div>
                  <div style={{ fontSize: 12, color: '#e74c3c' }}>위반 {compareResult.newSummary.failedChecks}건</div>
                </div>
              </div>

              {/* 변동 요약 */}
              <div style={{ display: 'flex', gap: 12, marginBottom: 12, flexWrap: 'wrap' }}>
                <DiffBadge label="준수율 변동" value={`${(compareResult.newSummary.passRate - compareResult.oldSummary.passRate).toFixed(1)}%`} positive={compareResult.newSummary.passRate >= compareResult.oldSummary.passRate} />
                <DiffBadge label="신규 위반" value={`${compareResult.newViolations.length}건`} positive={false} zero={compareResult.newViolations.length === 0} />
                <DiffBadge label="실제 조치 해결" value={`${compareResult.resolved.length}건`} positive={true} zero={compareResult.resolved.length === 0} />
                <DiffBadge label="예외 처리 제외" value={`${compareResult.exceptionResolved?.length || 0}건`} neutral />
                <DiffBadge label="변동 없는 위반" value={`${compareResult.unchangedFail}건`} neutral />
                <DiffBadge label="신규 평가 대상" value={`${(compareResult.newChecksAdded?.length || 0) + (compareResult.newPasses?.length || 0)}건`} neutral />
                <DiffBadge label="평가 대상 제외" value={`${(compareResult.removedFails?.length || 0) + (compareResult.removedPasses?.length || 0)}건`} neutral />
              </div>

              {/* 준수율 변동 원인 분석 (예외 영향이 있을 때만) */}
              {(compareResult.exceptionResolved?.length || 0) > 0 && (
                <div style={{ marginBottom: 20, padding: '12px 16px', background: '#fffbeb', border: '1px solid #fde68a', borderRadius: 8, fontSize: 13 }}>
                  <div style={{ fontWeight: 600, color: '#92400e', marginBottom: 6 }}>⚠️ 준수율 변동 원인 분석</div>
                  <div style={{ color: '#555', lineHeight: 1.7 }}>
                    전체 준수율 변동 <strong>{compareResult.rateDelta >= 0 ? '+' : ''}{compareResult.rateDelta}%p</strong> 중,
                    예외 처리로 인한 상승분은 <strong style={{ color: '#ea580c' }}>+{compareResult.exceptionRateImpact}%p</strong>입니다.
                    <br />
                    실제 보안 개선분: <strong style={{ color: compareResult.actualImprovement >= 0 ? '#27ae60' : '#e74c3c' }}>{compareResult.actualImprovement >= 0 ? '+' : ''}{compareResult.actualImprovement}%p</strong>
                  </div>
                </div>
              )}

              {/* 신규 위반 (PASS → FAIL, 실제 악화) */}
              {compareResult.newViolations.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <h4 style={{ fontSize: 13, color: '#e74c3c', marginBottom: 8 }}>🆕 신규 위반 ({compareResult.newViolations.length}건)</h4>
                  <div style={{ fontSize: 11, color: '#999', marginBottom: 8 }}>이전 준수였으나 현재 위반으로 변경된 항목</div>
                  {compareResult.newViolations.map((item, i) => (
                    <CompareItem key={i} item={item} />
                  ))}
                </div>
              )}

              {/* 실제 조치로 해결된 위반 (FAIL → PASS, 예외 아님) */}
              {compareResult.resolved.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <h4 style={{ fontSize: 13, color: '#27ae60', marginBottom: 8 }}>✅ 실제 조치로 해결 ({compareResult.resolved.length}건)</h4>
                  <div style={{ fontSize: 11, color: '#999', marginBottom: 8 }}>실제 보안 조치로 위반이 해소된 항목</div>
                  {compareResult.resolved.map((item, i) => (
                    <CompareItem key={i} item={item} resolved />
                  ))}
                </div>
              )}

              {/* 예외 처리로 제외된 위반 (FAIL → PASS, 예외 등록) */}
              {(compareResult.exceptionResolved?.length || 0) > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <h4 style={{ fontSize: 13, color: '#ea580c', marginBottom: 8 }}>🟠 예외 처리로 제외 ({compareResult.exceptionResolved.length}건)</h4>
                  <div style={{ fontSize: 11, color: '#999', marginBottom: 8 }}>실제 조치가 아닌 예외 등록으로 위반에서 제외된 항목 (보안 개선 아님)</div>
                  {compareResult.exceptionResolved.map((item, i) => (
                    <CompareItem key={i} item={item} exception />
                  ))}
                </div>
              )}

              {/* 신규 평가 대상 (접힘, 토글) */}
              {((compareResult.newChecksAdded?.length || 0) + (compareResult.newPasses?.length || 0)) > 0 && (
                <div style={{ marginTop: 12, border: '1px solid #eee', borderRadius: 6, overflow: 'hidden' }}>
                  <button
                    onClick={() => setShowNewScope(v => !v)}
                    style={{ width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: '#fafafa', border: 'none', cursor: 'pointer', fontSize: 13, fontWeight: 600, color: '#555' }}
                  >
                    <span>📋 신규 평가 대상 ({(compareResult.newChecksAdded?.length || 0) + (compareResult.newPasses?.length || 0)}건) · 위반 {compareResult.newChecksAdded?.length || 0}건 / 준수 {compareResult.newPasses?.length || 0}건</span>
                    <span style={{ color: '#999' }}>{showNewScope ? '▲' : '▼'}</span>
                  </button>
                  {showNewScope && (
                    <div style={{ padding: 14 }}>
                      <div style={{ fontSize: 11, color: '#999', marginBottom: 10 }}>
                        이전 점검에는 없던 항목. 신규 리소스 생성이나 스캔 범위 변경으로 평가 대상이 추가된 경우.
                      </div>
                      {(compareResult.newChecksAdded?.length || 0) > 0 && (
                        <div style={{ marginBottom: 12 }}>
                          <h5 style={{ fontSize: 12, color: '#e74c3c', margin: '0 0 6px' }}>신규 위반 ({compareResult.newChecksAdded.length}건)</h5>
                          {compareResult.newChecksAdded.map((item, i) => (
                            <CompareItem key={i} item={item} />
                          ))}
                        </div>
                      )}
                      {(compareResult.newPasses?.length || 0) > 0 && (
                        <div>
                          <h5 style={{ fontSize: 12, color: '#27ae60', margin: '0 0 6px' }}>신규 준수 ({compareResult.newPasses.length}건)</h5>
                          {compareResult.newPasses.map((item, i) => (
                            <CompareItem key={i} item={item} resolved />
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}

              {/* 평가 대상 제외 (접힘, 토글) */}
              {((compareResult.removedFails?.length || 0) + (compareResult.removedPasses?.length || 0)) > 0 && (
                <div style={{ marginTop: 8, border: '1px solid #eee', borderRadius: 6, overflow: 'hidden' }}>
                  <button
                    onClick={() => setShowRemovedScope(v => !v)}
                    style={{ width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: '#fafafa', border: 'none', cursor: 'pointer', fontSize: 13, fontWeight: 600, color: '#555' }}
                  >
                    <span>🗑️ 평가 대상 제외 ({(compareResult.removedFails?.length || 0) + (compareResult.removedPasses?.length || 0)}건) · 위반 {compareResult.removedFails?.length || 0}건 / 준수 {compareResult.removedPasses?.length || 0}건</span>
                    <span style={{ color: '#999' }}>{showRemovedScope ? '▲' : '▼'}</span>
                  </button>
                  {showRemovedScope && (
                    <div style={{ padding: 14 }}>
                      <div style={{ fontSize: 11, color: '#999', marginBottom: 10 }}>
                        이전 점검에 있었으나 현재 점검에서 사라진 항목. 리소스 삭제나 스캔 범위 축소로 평가 대상에서 제외된 경우.
                      </div>
                      {(compareResult.removedFails?.length || 0) > 0 && (
                        <div style={{ marginBottom: 12 }}>
                          <h5 style={{ fontSize: 12, color: '#e74c3c', margin: '0 0 6px' }}>제외된 위반 ({compareResult.removedFails.length}건)</h5>
                          {compareResult.removedFails.map((item, i) => (
                            <CompareItem key={i} item={item} />
                          ))}
                        </div>
                      )}
                      {(compareResult.removedPasses?.length || 0) > 0 && (
                        <div>
                          <h5 style={{ fontSize: 12, color: '#27ae60', margin: '0 0 6px' }}>제외된 준수 ({compareResult.removedPasses.length}건)</h5>
                          {compareResult.removedPasses.map((item, i) => (
                            <CompareItem key={i} item={item} resolved />
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
            )}
          </div>
        )}

        {/* 예외 관리 */}
        <div style={{ ...s.card, marginTop: 16 }}>
          <div style={{ ...s.cardHeader, justifyContent: 'space-between' }}>
            <h3 style={s.cardTitle}>⚠️ 예외 관리 ({exceptions.length}건)</h3>
            <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
              <span style={{ fontSize: 12, color: '#666' }}>예외 파일 업로드 (고객 보고서에서 내보낸 JSON)</span>
              <input type="file" accept=".json" style={{ display: 'none' }} onChange={async (e) => {
                const file = e.target.files[0]
                if (!file) return
                try {
                  const text = await file.text()
                  const data = JSON.parse(text)
                  const excs = data.exceptions || data
                  const fileAccountId = data.accountId || ''
                  if (!Array.isArray(excs) || excs.length === 0) { notify('유효한 예외 항목이 없습니다.', 'error'); return }
                  // 프론트 1차 검증: 파일 계정과 대상 계정 불일치 경고
                  if (fileAccountId && fileAccountId !== selectedAccount.id) {
                    if (!confirm(`경고: 이 예외 파일은 계정 ${fileAccountId}의 것입니다.\n현재 대상 계정(${selectedAccount.id})과 다릅니다.\n\n계속 진행하면 서버에서 거부됩니다. 그래도 시도하시겠습니까?`)) {
                      e.target.value = ''
                      return
                    }
                  }
                  const res = await uploadExceptions(selectedAccount.id, excs, fileAccountId)
                  let msg = `${res.created || 0}건 예외 등록 완료`
                  if (res.skipped) msg += `, ${res.skipped}건 스킵`
                  if (res.rejected?.length) msg += ` (계정 불일치 ${res.rejected.length}건 거부)`
                  notify(msg, res.rejected?.length ? 'error' : 'success')
                  const refreshed = await getExceptions(selectedAccount.id)
                  setExceptions(refreshed?.exceptions || [])
                } catch (err) {
                  // 서버 검증 실패 (계정 불일치 등)
                  notify(`업로드 실패: ${err.message}`, 'error')
                }
                e.target.value = ''
              }} />
              <span style={{ padding: '6px 14px', background: '#f59e0b', color: '#fff', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' }}>📂 파일 선택</span>
            </label>
          </div>
          {exceptions.length > 0 ? (
            <div style={{ padding: 16, maxHeight: 300, overflowY: 'auto' }}>
              {exceptions.map((exc, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 12px', background: '#fefce8', border: '1px solid #fde68a', borderRadius: 4, marginBottom: 6, fontSize: 12 }}>
                  <span style={{ padding: '2px 6px', background: exc.type === 'ALL' ? '#dc2626' : exc.type === 'PATTERN' ? '#ea580c' : '#2563eb', color: '#fff', borderRadius: 3, fontSize: 10, fontWeight: 600 }}>{exc.type}</span>
                  <span style={{ flex: 1, color: '#555' }}>
                    <strong>{exc.checkId}</strong>
                    {exc.resourceArn !== '*' && <span style={{ color: '#999', marginLeft: 6 }}>{exc.resourceArn}</span>}
                    {exc.expiresAt && <span style={{ color: '#ea580c', marginLeft: 6, fontSize: 10 }}>만료: {new Date(exc.expiresAt).toLocaleDateString('ko-KR')}</span>}
                  </span>
                  <span style={{ color: '#92400e', fontSize: 11 }}>{exc.reason || '-'}</span>
                  <button onClick={async () => {
                    try {
                      await deleteException(selectedAccount.id, exc.exceptionKey)
                      setExceptions(prev => prev.filter((_, idx) => idx !== i))
                      notify('예외 삭제 완료', 'success')
                    } catch (err) { notify(`삭제 실패: ${err.message}`, 'error') }
                  }} style={{ background: 'none', border: 'none', color: '#e74c3c', cursor: 'pointer', fontSize: 14, fontWeight: 700 }}>×</button>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ padding: 20, textAlign: 'center', color: '#999', fontSize: 13 }}>등록된 예외 항목이 없습니다.</div>
          )}
        </div>

        <Modal open={!!detailModal} onClose={() => setDetailModal(null)} title="작업 상세보기">
          {detailModal && (
            <div>
              {[['Job ID', detailModal.jobId], ['계정', detailModal.accountId], ['고객사', detailModal.customerName || '-'], ['프레임워크', getFrameworkDisplayName(detailModal.framework)], ['시작', detailModal.startTime ? new Date(detailModal.startTime).toLocaleString('ko-KR') : '-'], ['소요 시간', formatDuration(detailModal.startTime, isJobFinished(detailModal.status) ? detailModal.timestamp : null)]].map(([l, v]) => (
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
              {modalFiles.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <h4 style={{ fontSize: 14, marginBottom: 8 }}>다운로드</h4>
                  {filterFiles(modalFiles, detailModal.framework).map((f, i) => (
                    <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 12px', background: '#fafafa', border: '1px solid #eee', borderRadius: 4, marginBottom: 6, fontSize: 13 }}>
                      <span style={{ display: 'flex', alignItems: 'center', gap: 8, minWidth: 0 }}>
                        <a href={f.downloadUrl || f.url} target="_blank" rel="noreferrer" style={{ color: '#5b6abf', fontWeight: 500, textDecoration: 'none', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.fileName}</a>
                        {f.size != null && <span style={{ color: '#999', fontSize: 11, flexShrink: 0 }}>({formatBytes(f.size)})</span>}
                      </span>
                      <a href={f.downloadUrl || f.url} download={f.fileName} style={{ padding: '4px 10px', background: '#5b6abf', color: '#fff', borderRadius: 3, fontSize: 11, textDecoration: 'none', flexShrink: 0, marginLeft: 8 }}>다운로드</a>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </Modal>
      </Layout>
    )
  }

  // 계정 목록 뷰
  return (
    <Layout title="Accounts">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}
      <div style={s.card}>
        <div style={{ ...s.cardHeader, justifyContent: 'space-between' }}>
          <h3 style={s.cardTitle}>점검 계정 목록</h3>
          <input value={search} onChange={e => setSearch(e.target.value)} placeholder="🔍 계정 ID, 이름 검색..." style={s.searchInput} />
        </div>
        <div style={{ overflowX: 'auto', minHeight: 600 }}>
          <table style={s.table}>
            <thead><tr>
              <th style={s.thSort} onClick={() => toggleSort('id')}>계정 ID{sortIcon('id')}</th>
              <th style={s.thSort} onClick={() => toggleSort('name')}>계정명{sortIcon('name')}</th>
              <th style={s.thSort} onClick={() => toggleSort('email')}>이메일{sortIcon('email')}</th>
              <th style={s.thSort} onClick={() => toggleSort('jobCount')}>점검 횟수{sortIcon('jobCount')}</th>
              <th style={s.th}>최근 상태</th>
              <th style={s.thSort} onClick={() => toggleSort('lastTime')}>최근 점검{sortIcon('lastTime')}</th>
            </tr></thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={6} style={{ textAlign: 'center', padding: 40 }}><Spinner /></td></tr>
              ) : filtered.length === 0 ? (
                <tr><td colSpan={6} style={{ textAlign: 'center', padding: 40, color: '#aaa' }}>점검 이력이 있는 계정이 없습니다.</td></tr>
              ) : filtered.map(a => (
                <tr key={a.id} onClick={() => setSelectedAccount(a)} style={{ ...s.tr, cursor: 'pointer' }}>
                  <td style={s.td}><strong>{a.id}</strong></td>
                  <td style={s.td}>{a.name}</td>
                  <td style={s.td}><span style={{ fontSize: 12 }}>{a.email}</span></td>
                  <td style={s.td}><span style={{ color: '#5b6abf', fontWeight: 600 }}>{a.jobCount}회</span></td>
                  <td style={s.td}><StatusBadge status={a.lastStatus} /></td>
                  <td style={s.td}><span style={{ fontSize: 12 }}>{a.lastTime ? new Date(a.lastTime).toLocaleString('ko-KR') : '-'}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  )
}

function cmpLabel(sm) {
  const dt = sm.timestamp ? new Date(sm.timestamp) : null
  const dstr = dt ? `${dt.getMonth() + 1}/${dt.getDate()} ${String(dt.getHours()).padStart(2, '0')}:${String(dt.getMinutes()).padStart(2, '0')}` : (sm.jobId || '').substring(0, 8)
  const rate = sm.passRate != null ? ` (${sm.passRate}%)` : ''
  return `${dstr}${rate}`
}

function KpiCard({ label, value, color, large }) {
  return (
    <div style={{ background: '#fff', border: '1px solid #e8e8ec', borderRadius: 8, padding: large ? '20px 24px' : '16px 20px', flex: large ? 1 : undefined }}>
      <div style={{ fontSize: 11, color: '#999', marginBottom: 6 }}>{label}</div>
      <div style={{ fontSize: large ? 28 : 20, fontWeight: 700, color: color || '#333' }}>{value}</div>
    </div>
  )
}

function LineChart({ data }) {
  if (!data || data.length < 2) return null
  const W = 900, H = 160, PL = 45, PR = 20, PT = 20, PB = 40
  const cw = W - PL - PR, ch = H - PT - PB
  const rates = data.map(d => d.passRate ? parseFloat(d.passRate) : 0)
  const min = Math.max(Math.floor(Math.min(...rates) / 10) * 10 - 10, 0)
  const max = Math.min(Math.ceil(Math.max(...rates) / 10) * 10 + 10, 100)
  const range = max - min || 1

  const points = data.map((d, i) => {
    const x = PL + (i / (data.length - 1)) * cw
    const y = PT + ch - ((rates[i] - min) / range) * ch
    const dt = d.timestamp ? new Date(d.timestamp) : null
    const label = dt ? `${dt.getMonth() + 1}/${dt.getDate()}` : ''
    return { x, y, rate: rates[i], label }
  })

  const linePath = points.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ')
  const areaPath = linePath + ` L${points[points.length - 1].x},${PT + ch} L${points[0].x},${PT + ch} Z`

  // Y축 눈금
  const yTicks = []
  for (let v = min; v <= max; v += Math.ceil(range / 4 / 5) * 5) {
    const y = PT + ch - ((v - min) / range) * ch
    yTicks.push({ v, y })
  }

  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', height: 'auto' }} preserveAspectRatio="xMidYMid meet">
      {/* 그리드 */}
      {yTicks.map((t, i) => (
        <g key={i}>
          <line x1={PL} y1={t.y} x2={W - PR} y2={t.y} stroke="#f0f0f0" strokeWidth="1" />
          <text x={PL - 6} y={t.y + 3} textAnchor="end" fontSize="11" fill="#999">{t.v}%</text>
        </g>
      ))}
      {/* 영역 */}
      <path d={areaPath} fill="rgba(91,106,191,0.08)" />
      {/* 선 */}
      <path d={linePath} fill="none" stroke="#5b6abf" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      {/* 점 + 라벨 */}
      {points.map((p, i) => (
        <g key={i}>
          <circle cx={p.x} cy={p.y} r="4" fill="#fff" stroke="#5b6abf" strokeWidth="2" />
          <text x={p.x} y={p.y - 10} textAnchor="middle" fontSize="11" fill="#333" fontWeight="600">{p.rate}%</text>
          <text x={p.x} y={PT + ch + 16} textAnchor="middle" fontSize="10" fill="#999">{p.label}</text>
        </g>
      ))}
    </svg>
  )
}

function DiffBadge({ label, value, positive, zero, neutral }) {
  const bg = neutral ? '#f5f5f5' : zero ? '#f5f5f5' : positive ? '#eafaf1' : '#fef2f2'
  const color = neutral ? '#666' : zero ? '#999' : positive ? '#27ae60' : '#e74c3c'
  const arrow = neutral || zero ? '' : positive ? '▲ ' : '▼ '
  return (
    <div style={{ padding: '10px 16px', background: bg, borderRadius: 6, flex: 1, minWidth: 120 }}>
      <div style={{ fontSize: 11, color: '#999', marginBottom: 4 }}>{label}</div>
      <div style={{ fontSize: 16, fontWeight: 700, color }}>{arrow}{value}</div>
    </div>
  )
}

function CompareItem({ item, resolved, exception }) {
  const sevColors = { critical: '#e74c3c', high: '#e67e22', medium: '#f1c40f', low: '#3498db' }
  const sevColor = sevColors[item.severity?.toLowerCase()] || '#999'
  const bg = exception ? '#fff7ed' : resolved ? '#f0faf4' : '#fef8f8'
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 12px', background: bg, borderRadius: 4, marginBottom: 4, fontSize: 12 }}>
      <span style={{ padding: '2px 8px', background: sevColor, color: '#fff', borderRadius: 3, fontSize: 10, fontWeight: 600, textTransform: 'uppercase', flexShrink: 0 }}>{item.severity}</span>
      <span style={{ color: '#555', flex: 1 }}>{item.titleKr || item.title}</span>
      {exception && item.exceptionCount > 0 && <span style={{ color: '#ea580c', fontSize: 11, flexShrink: 0 }}>예외 {item.exceptionCount}건</span>}
      <span style={{ color: '#999', fontSize: 11, flexShrink: 0 }}>{item.service}</span>
    </div>
  )
}

const s = {
  card: { background: '#fff', borderRadius: 8, border: '1px solid #e8e8ec', overflow: 'hidden' },
  cardHeader: { padding: '14px 20px', borderBottom: '1px solid #f0f0f4', display: 'flex', alignItems: 'center' },
  cardTitle: { margin: 0, fontSize: 14, fontWeight: 600, color: '#333' },
  searchInput: { padding: '6px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, outline: 'none', width: 280 },
  backBtn: { background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 13, fontWeight: 500, padding: 0 },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { padding: '10px 12px', textAlign: 'center', borderBottom: '2px solid #eee', background: '#fafafa', fontSize: 12, fontWeight: 600, color: '#666' },
  thSort: { padding: '10px 12px', textAlign: 'center', borderBottom: '2px solid #eee', background: '#fafafa', fontSize: 12, fontWeight: 600, color: '#666', cursor: 'pointer', userSelect: 'none' },
  td: { padding: '10px 12px', textAlign: 'center', borderBottom: '1px solid #f0f0f0', fontSize: 13 },
  tr: { transition: 'background 0.15s' },
  linkBtn: { background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 12, fontWeight: 500, textDecoration: 'underline' },
  cmpSelect: { padding: '4px 8px', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, outline: 'none', maxWidth: 160, cursor: 'pointer' },
}
