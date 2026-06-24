import { useState, useEffect, useCallback, useRef } from 'react'
import Layout from '../components/Layout'
import Modal from '../components/Modal'
import Notification from '../components/Notification'
import Spinner from '../components/Spinner'
import { listRequests, approveRequest, rejectRequest, checkStatus } from '../services/api'
import { getFrameworkDisplayName } from '../services/config'

const STATUS_STYLE = {
  PENDING: { bg: '#fffbeb', color: '#b45309', label: '승인 대기' },
  APPROVED: { bg: '#eff6ff', color: '#2563eb', label: '승인됨' },
  RUNNING: { bg: '#eff6ff', color: '#2563eb', label: '점검 중' },
  COMPLETED: { bg: '#ecfdf5', color: '#059669', label: '완료' },
  REJECTED: { bg: '#fef2f2', color: '#dc2626', label: '반려' },
  FAILED: { bg: '#fef2f2', color: '#dc2626', label: '실패' },
}

function StatusTag({ status }) {
  const st = STATUS_STYLE[status] || { bg: '#f5f5f5', color: '#666', label: status }
  return <span style={{ padding: '3px 10px', borderRadius: 12, fontSize: 11, fontWeight: 600, background: st.bg, color: st.color }}>{st.label}</span>
}

// 신청의 대상 계정 목록 (다중 계정 + 단일 계정 호환)
function getAccountIds(req) {
  if (Array.isArray(req.accountIds) && req.accountIds.length) return req.accountIds
  if (req.accountId) return [req.accountId]
  return []
}
function accountSummary(req) {
  const ids = getAccountIds(req)
  if (ids.length === 0) return '-'
  if (ids.length === 1) return ids[0]
  return `${ids[0]} 외 ${ids.length - 1}개`
}

// 승인된 신청의 점검 진행 요약 (jobStatuses 기반)
const ACTIVE_ST = ['QUEUED', 'PENDING', 'STARTING', 'RUNNING']
function progressSummary(req, jobStatuses) {
  if (req.status !== 'APPROVED' || !Array.isArray(req.jobs) || req.jobs.length === 0) return null
  const total = req.jobs.length
  let done = 0, failed = 0, running = 0
  for (const j of req.jobs) {
    const st = jobStatuses[j.jobId]
    if (!st) continue
    if (st.status === 'COMPLETED') done++
    else if (st.status === 'FAILED' || st.status === 'Terminated' || st.status === 'TERMINATED') failed++
    else if (ACTIVE_ST.includes(st.status)) running++
  }
  const allDone = done + failed >= total
  return { total, done, failed, running, allDone }
}

export default function Requests() {
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [notification, setNotification] = useState(null)
  const [detail, setDetail] = useState(null)
  const [busy, setBusy] = useState('')
  const [filter, setFilter] = useState('ALL')
  const [jobStatuses, setJobStatuses] = useState({})  // { jobId: {status, progress} }
  const jobStatusesRef = useRef({})
  useEffect(() => { jobStatusesRef.current = jobStatuses }, [jobStatuses])

  const notify = useCallback((msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() }), [])

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const r = await listRequests()
      setRequests(r?.requests || [])
    } catch (e) { notify('신청 목록 로드 실패: ' + e.message, 'error') }
    finally { setLoading(false) }
  }, [notify])

  useEffect(() => { load() }, [load])

  // [B] 승인된 신청의 연결 점검 진행도 폴링
  // 각 request.jobs[].jobId 의 상태를 조회해 "M/N 완료" 등으로 표시.
  useEffect(() => {
    const ACTIVE = ['QUEUED', 'PENDING', 'STARTING', 'RUNNING']
    const jobIds = []
    for (const r of requests) {
      if (r.status === 'APPROVED' && Array.isArray(r.jobs)) {
        for (const j of r.jobs) if (j.jobId) jobIds.push(j.jobId)
      }
    }
    if (jobIds.length === 0) return

    let cancelled = false
    const poll = async () => {
      const results = await Promise.all(jobIds.map(async id => {
        try { const st = await checkStatus(id); return [id, { status: st.status, progress: st.progress || 0 }] }
        catch { return [id, null] }
      }))
      if (cancelled) return
      setJobStatuses(prev => {
        const next = { ...prev }
        for (const [id, v] of results) if (v) next[id] = v
        return next
      })
    }
    poll()
    const anyActive = () => Object.values(jobStatusesRef.current).some(s => ACTIVE.includes(s.status))
    const timer = setInterval(() => { if (anyActive()) poll(); }, 8000)
    return () => { cancelled = true; clearInterval(timer) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requests])

  const handleApprove = async (req) => {
    const ids = getAccountIds(req)
    if (!confirm(`[${req.customerCompany}] ${ids.length}개 계정 점검을 승인하시겠습니까?\n대상: ${ids.join(', ')}\n\n승인 시 각 계정에 대해 점검이 시작됩니다.`)) return
    setBusy(req.requestId)
    try {
      const r = await approveRequest(req.requestId)
      const n = (r.jobs || []).filter(j => j.jobId).length
      notify(`승인 완료. ${n}개 계정 점검 시작됨`, 'success')
      setDetail(null)
      load()
    } catch (e) { notify('승인 실패: ' + e.message, 'error') }
    finally { setBusy('') }
  }

  const handleReject = async (req) => {
    const reason = prompt('반려 사유를 입력하세요 (선택):', '')
    if (reason === null) return
    setBusy(req.requestId)
    try {
      await rejectRequest(req.requestId, reason)
      notify('반려 처리되었습니다.', 'success')
      setDetail(null)
      load()
    } catch (e) { notify('반려 실패: ' + e.message, 'error') }
    finally { setBusy('') }
  }

  const pendingCount = requests.filter(r => r.status === 'PENDING').length
  const filtered = filter === 'ALL' ? requests : requests.filter(r => r.status === filter)

  return (
    <Layout title="점검 신청">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16, marginBottom: 16 }}>
        <Kpi label="전체 신청" value={`${requests.length}건`} />
        <Kpi label="승인 대기" value={`${pendingCount}건`} color={pendingCount ? '#b45309' : '#333'} />
        <Kpi label="완료" value={`${requests.filter(r => r.status === 'COMPLETED').length}건`} color="#059669" />
      </div>

      <div style={s.card}>
        <div style={{ ...s.cardHeader, justifyContent: 'space-between' }}>
          <h3 style={s.cardTitle}>신청 목록</h3>
          <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <select value={filter} onChange={e => setFilter(e.target.value)} style={{ padding: '5px 8px', border: '1px solid #ddd', borderRadius: 4, fontSize: 12 }}>
              <option value="ALL">전체</option>
              <option value="PENDING">승인 대기</option>
              <option value="APPROVED">승인됨</option>
              <option value="REJECTED">반려</option>
            </select>
            <button onClick={load} style={s.refreshBtn}>새로고침</button>
          </div>
        </div>
        <div style={{ overflowX: 'auto' }}>
          <table style={s.table}>
            <thead><tr>
              <th style={s.th}>접수번호</th><th style={s.th}>고객사</th><th style={s.th}>대상 계정</th>
              <th style={s.th}>프레임워크</th><th style={s.th}>상태</th><th style={s.th}>점검 진행</th><th style={s.th}>신청일시</th><th style={s.th}>액션</th>
            </tr></thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={8} style={{ textAlign: 'center', padding: 40 }}><Spinner /></td></tr>
              ) : filtered.length === 0 ? (
                <tr><td colSpan={8} style={{ textAlign: 'center', padding: 40, color: '#aaa', fontSize: 13 }}>신청이 없습니다.</td></tr>
              ) : filtered.map(req => (
                <tr key={req.requestId}>
                  <td style={s.td}><button style={s.linkBtn} onClick={() => setDetail(req)}>{req.requestId.replace('req-', '')}</button></td>
                  <td style={s.td}>{req.customerCompany}</td>
                  <td style={s.td}><span style={{ fontSize: 12 }}>{accountSummary(req)}</span></td>
                  <td style={s.td}><span style={{ fontSize: 11 }}>{getFrameworkDisplayName(req.framework)}</span></td>
                  <td style={s.td}><StatusTag status={req.status} /></td>
                  <td style={s.td}>{renderProgress(req, jobStatuses)}</td>
                  <td style={s.td}><span style={{ fontSize: 12 }}>{req.submittedAt ? new Date(req.submittedAt).toLocaleString('ko-KR') : '-'}</span></td>
                  <td style={s.td}>
                    {req.status === 'PENDING' ? (
                      <div style={{ display: 'flex', gap: 6, justifyContent: 'center' }}>
                        <button disabled={busy === req.requestId} onClick={() => handleApprove(req)} style={s.approveBtn}>승인</button>
                        <button disabled={busy === req.requestId} onClick={() => handleReject(req)} style={s.rejectBtn}>반려</button>
                      </div>
                    ) : <span style={{ fontSize: 12, color: '#999' }}>-</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={!!detail} onClose={() => setDetail(null)} title="신청 상세">
        {detail && (
          <div>
            {[
              ['접수번호', detail.requestId], ['상태', null], ['신청자', detail.customerName], ['고객사', detail.customerCompany],
              ['이메일', detail.customerEmail], ['연락처', detail.customerPhone || '-'],
              ['대상 계정', getAccountIds(detail).join(', ') || '-'],
              ['프레임워크', getFrameworkDisplayName(detail.framework)], ['메모', detail.memo || '-'],
              ['신청일시', detail.submittedAt ? new Date(detail.submittedAt).toLocaleString('ko-KR') : '-'],
              (detail.jobs && detail.jobs.length) ? ['연결된 Job', detail.jobs.map(j => `${j.accountId}: ${j.jobId || '실패'}${jobStatuses[j.jobId] ? ` [${jobStatuses[j.jobId].status}${ACTIVE_ST.includes(jobStatuses[j.jobId].status) ? ` ${jobStatuses[j.jobId].progress}%` : ''}]` : ''}`).join('\n')] : null,
              detail.rejectReason ? ['반려사유', detail.rejectReason] : null,
            ].filter(Boolean).map(([l, v]) => (
              <div key={l} style={{ display: 'flex', justifyContent: 'space-between', gap: 12, padding: '8px 0', borderBottom: '1px solid #f0f0f0', fontSize: 13 }}>
                <span style={{ fontWeight: 500, color: '#555', flexShrink: 0 }}>{l}</span>
                {l === '상태' ? <StatusTag status={detail.status} /> : <span style={{ textAlign: 'right', wordBreak: 'break-all', whiteSpace: 'pre-line' }}>{v}</span>}
              </div>
            ))}
            {detail.status === 'PENDING' && (
              <div style={{ display: 'flex', gap: 8, marginTop: 16 }}>
                <button disabled={busy === detail.requestId} onClick={() => handleApprove(detail)} style={{ ...s.approveBtn, flex: 1, padding: '10px' }}>승인 후 점검 시작</button>
                <button disabled={busy === detail.requestId} onClick={() => handleReject(detail)} style={{ ...s.rejectBtn, flex: 1, padding: '10px' }}>반려</button>
              </div>
            )}
          </div>
        )}
      </Modal>
    </Layout>
  )
}

function renderProgress(req, jobStatuses) {
  const p = progressSummary(req, jobStatuses)
  if (!p) return <span style={{ fontSize: 12, color: '#ccc' }}>-</span>
  const color = p.failed > 0 ? '#dc2626' : p.allDone ? '#059669' : '#2563eb'
  const label = p.allDone
    ? (p.failed > 0 ? `완료 ${p.done}/${p.total} (실패 ${p.failed})` : `완료 ${p.done}/${p.total}`)
    : `점검 중 ${p.done}/${p.total}`
  return <span style={{ fontSize: 12, fontWeight: 600, color }}>{label}</span>
}

function Kpi({ label, value, color }) {
  return (
    <div style={{ background: '#fff', border: '1px solid #e8e8ec', borderRadius: 8, padding: '16px 20px' }}>
      <div style={{ fontSize: 11, color: '#999', marginBottom: 6 }}>{label}</div>
      <div style={{ fontSize: 22, fontWeight: 700, color: color || '#333' }}>{value}</div>
    </div>
  )
}

const s = {
  card: { background: '#fff', borderRadius: 8, border: '1px solid #e8e8ec', overflow: 'hidden' },
  cardHeader: { padding: '14px 20px', borderBottom: '1px solid #f0f0f4', display: 'flex', alignItems: 'center' },
  cardTitle: { margin: 0, fontSize: 14, fontWeight: 600, color: '#333' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { padding: '10px 12px', textAlign: 'center', borderBottom: '2px solid #eee', background: '#fafafa', fontSize: 12, fontWeight: 600, color: '#666' },
  td: { padding: '10px 12px', textAlign: 'center', borderBottom: '1px solid #f0f0f0', fontSize: 13 },
  linkBtn: { background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 12, fontWeight: 500, textDecoration: 'underline' },
  refreshBtn: { padding: '5px 12px', background: '#f0f0f4', color: '#555', border: '1px solid #ddd', borderRadius: 4, fontSize: 12, cursor: 'pointer' },
  approveBtn: { padding: '5px 12px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' },
  rejectBtn: { padding: '5px 12px', background: '#fff', color: '#e74c3c', border: '1px solid #e74c3c', borderRadius: 4, fontSize: 12, fontWeight: 500, cursor: 'pointer' },
}
