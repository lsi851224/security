import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout'
import Modal from '../components/Modal'
import StatusBadge from '../components/StatusBadge'
import Notification from '../components/Notification'
import ActionDropdown from '../components/ActionDropdown'
import MultiAccountSelector from '../components/MultiAccountSelector'
import { loadSchedules, createSchedule, updateSchedule, deleteSchedule as apiDelete, runScheduleNow, loadAccounts as apiLoadAccounts } from '../services/api'

const HOURS = Array.from({ length: 24 }, (_, i) => i)
const MINUTES = Array.from({ length: 60 }, (_, i) => i)
const DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
const DAY_KR = { MON: '월', TUE: '화', WED: '수', THU: '목', FRI: '금', SAT: '토', SUN: '일' }

export default function Schedule() {
  const [schedules, setSchedules] = useState([])
  const [accounts, setAccounts] = useState([])
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [notification, setNotification] = useState(null)
  const [accDropdown, setAccDropdown] = useState(false)
  const [selectedIds, setSelectedIds] = useState([])

  // 모달
  const [modal, setModal] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState({ accountIds: [], customerNames: {}, type: 'daily', weekDays: [], monthDay: '1', hour: '9', minute: '0', roleName: 'SaltwareCrossAccount', externalId: 'REDACTED_EXTERNAL_ID' })
  const [showRole, setShowRole] = useState(false)

  const notify = useCallback((msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() }), [])

  const doLoad = useCallback(async () => {
    try { const data = await loadSchedules(); setSchedules(data || []) } catch (e) { notify('로드 실패: ' + e.message, 'error') }
  }, [notify])

  useEffect(() => { doLoad(); apiLoadAccounts().then(d => setAccounts(d || [])).catch(() => {}) }, [doLoad])

  // 외부 클릭 시 계정 드롭다운 닫기
  useEffect(() => {
    const handler = () => setAccDropdown(false)
    document.addEventListener('click', handler)
    return () => document.removeEventListener('click', handler)
  }, [])

  const filtered = schedules.filter(s => {
    const ms = !search || s.accountId.includes(search) || (s.customerName || '').toLowerCase().includes(search.toLowerCase())
    const mst = !statusFilter || (statusFilter === 'enabled' && s.enabled !== false) || (statusFilter === 'disabled' && s.enabled === false)
    return ms && mst
  })

  const openAdd = () => {
    setEditId(null)
    setForm({ accountIds: [], customerNames: {}, type: 'daily', weekDays: [], monthDay: '1', hour: '9', minute: '0', roleName: 'SaltwareCrossAccount', externalId: 'REDACTED_EXTERNAL_ID' })
    setShowRole(false)
    setModal(true)
  }

  const openEdit = (s) => {
    setEditId(s.scheduleId)
    setForm({ accountIds: [s.accountId], customerNames: { [s.accountId]: s.customerName || '' }, type: 'daily', weekDays: [], monthDay: '1', hour: '9', minute: '0', roleName: s.roleName || 'SaltwareCrossAccount', externalId: s.externalId || 'REDACTED_EXTERNAL_ID' })
    setModal(true)
  }

  const buildCron = () => {
    const { type, hour, minute, weekDays, monthDay } = form
    const h = String(hour), m = String(minute)
    if (type === 'daily') return { expr: `cron(${m} ${h} * * ? *)`, display: `매일 ${h.padStart(2, '0')}:${m.padStart(2, '0')}` }
    if (type === 'weekly') {
      if (weekDays.length === 0) { notify('요일을 선택해주세요.', 'error'); return null }
      return { expr: `cron(${m} ${h} ? * ${weekDays.join(',')} *)`, display: `매주 ${weekDays.map(d => DAY_KR[d]).join(',')} ${h.padStart(2, '0')}:${m.padStart(2, '0')}` }
    }
    return { expr: `cron(${m} ${h} ${monthDay} * ? *)`, display: `매월 ${monthDay}일 ${h.padStart(2, '0')}:${m.padStart(2, '0')}` }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (editId) {
      // 수정 모드: 단일 계정
      const aid = form.accountIds[0]
      if (!aid || !/^\d{12}$/.test(aid)) { notify('유효한 12자리 계정 ID를 입력해주세요.', 'error'); return }
      const cron = buildCron()
      if (!cron) return
      const accName = accounts.find(a => a.id === aid)?.name || aid
      const body = { accountId: aid, customerName: form.customerNames[aid] || accName, cronExpression: cron.expr, cronDisplayText: cron.display, roleName: form.roleName, externalId: form.externalId, isExternal: false }
      try { await updateSchedule(editId, body); notify('스케줄이 수정되었습니다.', 'success'); setModal(false); doLoad() }
      catch (e) { notify('실패: ' + e.message, 'error') }
    } else {
      // 추가 모드: 복수 계정
      if (form.accountIds.length === 0) { notify('계정을 선택해주세요.', 'error'); return }
      const cron = buildCron()
      if (!cron) return
      let success = 0, fail = 0
      for (const aid of form.accountIds) {
        const accName = accounts.find(a => a.id === aid)?.name || aid
        const body = { accountId: aid, customerName: form.customerNames[aid] || accName, cronExpression: cron.expr, cronDisplayText: cron.display, roleName: form.roleName, externalId: form.externalId, isExternal: false }
        try { await createSchedule(body); success++ }
        catch { fail++ }
      }
      if (success > 0) notify(`${success}개 스케줄 추가 완료${fail > 0 ? `, ${fail}개 실패` : ''}`, success > 0 && fail === 0 ? 'success' : 'info')
      if (fail > 0 && success === 0) notify(`${fail}개 스케줄 추가 실패`, 'error')
      setModal(false); doLoad()
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('스케줄을 삭제하시겠습니까?')) return
    try { await apiDelete(id); notify('삭제되었습니다.', 'success'); doLoad() } catch (e) { notify('삭제 실패: ' + e.message, 'error') }
  }

  const handleToggle = async (s) => {
    try { await updateSchedule(s.scheduleId, { enabled: s.enabled === false }); doLoad() } catch (e) { notify('상태 변경 실패: ' + e.message, 'error') }
  }

  const handleRun = async (id) => {
    if (!confirm('즉시 실행하시겠습니까?')) return
    try { await runScheduleNow(id); notify('스캔이 시작되었습니다.', 'success'); doLoad() } catch (e) { notify('실행 실패: ' + e.message, 'error') }
  }

  const toggleWeekDay = (day) => {
    setForm(f => ({ ...f, weekDays: f.weekDays.includes(day) ? f.weekDays.filter(d => d !== day) : [...f.weekDays, day] }))
  }

  const handleAccountsChange = (ids) => {
    setForm(f => {
      const names = { ...f.customerNames }
      ids.forEach(id => {
        if (!(id in names)) {
          const acc = accounts.find(a => a.id === id)
          names[id] = acc?.name || id
        }
      })
      return { ...f, accountIds: ids, customerNames: names }
    })
  }

  const toggleSelect = (id) => setSelectedIds(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id])
  const toggleSelectAll = () => {
    const allIds = filtered.map(sc => sc.scheduleId)
    setSelectedIds(prev => prev.length === allIds.length ? [] : allIds)
  }

  const handleBulkDelete = async () => {
    if (!selectedIds.length || !confirm(`${selectedIds.length}개 스케줄을 삭제하시겠습니까?`)) return
    let success = 0, fail = 0
    for (const id of selectedIds) {
      try { await apiDelete(id); success++ } catch { fail++ }
    }
    setSelectedIds([])
    notify(`${success}개 삭제 완료${fail > 0 ? `, ${fail}개 실패` : ''}`, success > 0 ? 'success' : 'error')
    doLoad()
  }

  const handleBulkRun = async () => {
    if (!selectedIds.length || !confirm(`${selectedIds.length}개 스케줄을 즉시 실행하시겠습니까?`)) return
    let success = 0, fail = 0
    for (const id of selectedIds) {
      try { await runScheduleNow(id); success++ } catch { fail++ }
    }
    setSelectedIds([])
    notify(`${success}개 실행 시작${fail > 0 ? `, ${fail}개 실패` : ''}`, success > 0 ? 'success' : 'error')
    doLoad()
  }

  return (
    <div style={{ minHeight: '100vh', background: '#f5f7fa' }}>
      <Layout title="스케줄 관리">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

      <div style={s.container}>
        <div style={s.card}>
          <div style={s.cardHeader}>
            <h2 style={{ margin: 0, color: '#2c3e50', fontSize: 18 }}>📅 스케줄 관리</h2>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
              {selectedIds.length > 0 && (
                <>
                  <span style={{ fontSize: 12, color: '#666' }}>{selectedIds.length}개 선택</span>
                  <button style={{ ...s.primaryBtn, background: '#5b6abf', padding: '8px 16px' }} onClick={handleBulkRun}>▶ 점검 실행</button>
                  <button style={{ ...s.primaryBtn, background: '#e74c3c', padding: '8px 16px' }} onClick={handleBulkDelete}>🗑 스케줄 삭제</button>
                </>
              )}
              <button style={s.primaryBtn} onClick={openAdd}>스케줄 추가</button>
            </div>
          </div>

          <div style={s.filterSection}>
            <input placeholder="🔍 계정 ID 또는 고객사명 검색..." value={search} onChange={e => setSearch(e.target.value)} style={s.searchInput} />
            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)} style={s.filterSelect}><option value="">전체 상태</option><option value="enabled">활성</option><option value="disabled">비활성</option></select>
          </div>

          <div style={{ overflowX: 'auto', minHeight: 800 }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr>
                <th style={s.th}><input type="checkbox" checked={filtered.length > 0 && selectedIds.length === filtered.length} onChange={toggleSelectAll} style={{ accentColor: '#5b6abf' }} /></th>
                <th style={s.th}>대상 계정</th><th style={s.th}>고객사</th><th style={s.th}>프레임워크</th><th style={s.th}>실행 주기</th><th style={s.th}>상태</th><th style={s.th}>최근 실행</th><th style={s.th}>최근 결과</th><th style={s.th}>작업</th>
              </tr></thead>
              <tbody>
                {filtered.length === 0 ? (
                  <tr><td colSpan={9} style={{ textAlign: 'center', padding: 40, color: '#999' }}>등록된 스케줄이 없습니다.</td></tr>
                ) : filtered.map(sc => {
                  const enabled = sc.enabled !== false
                  const checked = selectedIds.includes(sc.scheduleId)
                  return (
                    <tr key={sc.scheduleId} style={{ background: checked ? '#f5f6ff' : 'transparent' }}>
                      <td style={s.td}><input type="checkbox" checked={checked} onChange={() => toggleSelect(sc.scheduleId)} style={{ accentColor: '#5b6abf' }} /></td>
                      <td style={s.td}><strong>{sc.accountId}</strong></td>
                      <td style={s.td}>{sc.customerName || '-'}</td>
                      <td style={s.td}>Saltware SCR</td>
                      <td style={s.td}>{sc.cronDisplayText || sc.cronExpression || '-'}</td>
                      <td style={s.td}><StatusBadge status={enabled ? '✅ 활성' : '⏸ 비활성'} /></td>
                      <td style={s.td}>{sc.lastExecutionTime || '-'}</td>
                      <td style={s.td}>{sc.lastExecutionResult ? <StatusBadge status={sc.lastExecutionResult} /> : '-'}</td>
                      <td style={s.td}>
                        <ActionDropdown items={[
                          { label: '✏️ 수정', onClick: () => openEdit(sc) },
                          { label: enabled ? '⏸ 비활성화' : '▶ 활성화', onClick: () => handleToggle(sc) },
                          { label: '🗑️ 삭제', onClick: () => handleDelete(sc.scheduleId), danger: true },
                        ]} />
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* 스케줄 추가/수정 모달 */}
      <Modal open={modal} onClose={() => setModal(false)} title={editId ? '스케줄 수정' : '스케줄 추가'}>
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: 15 }}>
            <label style={s.label}>대상 계정 * {!editId && <span style={{ fontWeight: 400, color: '#999' }}>(여러 계정 선택 가능)</span>}</label>
            {editId ? (
              <input value={form.accountIds[0] || ''} disabled style={{ ...s.input, background: '#f0f0f0', color: '#666' }} />
            ) : (
              <MultiAccountSelector accounts={accounts} selected={form.accountIds} onChange={handleAccountsChange} max={30} />
            )}
          </div>
          {/* 계정별 고객사명 입력 */}
          {form.accountIds.length > 0 && (
            <div style={{ marginBottom: 15, padding: 12, background: '#fafafa', borderRadius: 6 }}>
              <label style={{ ...s.label, marginBottom: 8 }}>계정별 고객사 명 <span style={{ fontWeight: 400, color: '#999' }}>(미입력 시 계정명 사용)</span></label>
              {form.accountIds.map(id => {
                const acc = accounts.find(a => a.id === id)
                return (
                  <div key={id} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                    <span style={{ fontSize: 12, color: '#666', minWidth: 180 }}>{acc?.name || id} ({id})</span>
                    <input
                      value={form.customerNames[id] || ''}
                      onChange={e => setForm(f => ({ ...f, customerNames: { ...f.customerNames, [id]: e.target.value } }))}
                      placeholder={acc?.name || id}
                      style={{ ...s.input, flex: 1 }}
                    />
                  </div>
                )
              })}
            </div>
          )}
          <div style={{ marginBottom: 15 }}>
            <label style={s.label}>프레임워크</label>
            <input value="Saltware SCR 프레임워크 (KISA ISMS-P 2023)" disabled style={{ ...s.input, background: '#f0f0f0', color: '#666' }} />
          </div>
          <div style={{ marginBottom: 15 }}>
            <label style={s.label}>실행 주기 *</label>
            <div style={{ display: 'flex', gap: 10, marginBottom: 10 }}>
              {['daily', 'weekly', 'monthly'].map(t => (
                <label key={t} style={{ display: 'flex', alignItems: 'center', gap: 5, cursor: 'pointer', padding: '8px 16px', border: `2px solid ${form.type === t ? '#667eea' : '#e1e8ed'}`, borderRadius: 6, background: form.type === t ? '#f0f0ff' : 'white' }}>
                  <input type="radio" name="type" checked={form.type === t} onChange={() => setForm({ ...form, type: t })} style={{ display: 'none' }} />
                  {t === 'daily' ? '매일' : t === 'weekly' ? '매주' : '매월'}
                </label>
              ))}
            </div>
            {form.type === 'weekly' && (
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
                {DAYS.map(d => (
                  <label key={d} style={{ display: 'flex', alignItems: 'center', gap: 4, cursor: 'pointer', padding: '6px 12px', border: `1px solid ${form.weekDays.includes(d) ? '#667eea' : '#ddd'}`, borderRadius: 4, fontSize: 13, background: form.weekDays.includes(d) ? '#f0f0ff' : 'white' }}>
                    <input type="checkbox" checked={form.weekDays.includes(d)} onChange={() => toggleWeekDay(d)} style={{ display: 'none' }} />{DAY_KR[d]}
                  </label>
                ))}
              </div>
            )}
            {form.type === 'monthly' && (
              <div style={{ marginBottom: 10 }}>
                <select value={form.monthDay} onChange={e => setForm({ ...form, monthDay: e.target.value })} style={s.input}>
                  {[1, 5, 10, 15, 20, 25, 28].map(d => <option key={d} value={d}>{d}일</option>)}
                </select>
              </div>
            )}
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <label style={{ fontSize: 13, color: '#666', whiteSpace: 'nowrap' }}>실행 시간 (KST)</label>
              <select value={form.hour} onChange={e => setForm({ ...form, hour: e.target.value })} style={{ ...s.input, flex: 1 }}>
                {HOURS.map(h => <option key={h} value={h}>{String(h).padStart(2, '0')}시</option>)}
              </select>
              <select value={form.minute} onChange={e => setForm({ ...form, minute: e.target.value })} style={{ ...s.input, flex: 1 }}>
                {MINUTES.map(m => <option key={m} value={m}>{String(m).padStart(2, '0')}분</option>)}
              </select>
            </div>
          </div>

          <div style={{ marginTop: 15 }}>
            <div onClick={() => setShowRole(!showRole)} style={{ cursor: 'pointer', fontSize: 14, color: '#555', padding: 10, background: '#f8f9fa', borderRadius: 6 }}>
              ⚙️ 역할 설정 (선택사항) <span>{showRole ? '▼' : '▶'}</span>
            </div>
            {showRole && (
              <div style={{ marginTop: 10, padding: 15, background: '#fff8e1', border: '1px solid #ffc107', borderRadius: 8 }}>
                <div style={{ marginBottom: 10 }}><label style={{ fontSize: 13 }}>Role 이름</label><input value={form.roleName} onChange={e => setForm({ ...form, roleName: e.target.value })} style={s.input} /></div>
                <div><label style={{ fontSize: 13 }}>External ID</label><input value={form.externalId} onChange={e => setForm({ ...form, externalId: e.target.value })} style={s.input} /></div>
              </div>
            )}
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: 20 }}>
            <button type="button" onClick={() => setModal(false)} style={s.cancelBtn}>취소</button>
            <button type="submit" style={s.submitBtn}>저장</button>
          </div>
        </form>
      </Modal>
      </Layout>
    </div>
  )
}

const s = {
  container: { maxWidth: 1200, margin: '0 auto', padding: '30px 20px' },
  card: { background: 'white', borderRadius: 8, boxShadow: '0 2px 10px rgba(0,0,0,0.05)' },
  cardHeader: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: 20, borderBottom: '1px solid #e0e0e0' },
  addBtn: { padding: '10px 20px', background: '#5b6abf', color: 'white', border: 'none', borderRadius: 4, cursor: 'pointer', fontWeight: 500, fontSize: 13 },
  primaryBtn: { padding: '10px 24px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 13, fontWeight: 500, cursor: 'pointer' },
  filterSection: { padding: 20, background: '#f8f9fa', borderBottom: '1px solid #e0e0e0', display: 'flex', gap: 15, flexWrap: 'wrap', alignItems: 'center' },
  searchInput: { flex: 1, minWidth: 250, padding: '10px 15px', border: '1px solid #ddd', borderRadius: 6, fontSize: 14, outline: 'none' },
  filterSelect: { padding: '10px 15px', border: '1px solid #ddd', borderRadius: 6, fontSize: 14, background: 'white', cursor: 'pointer' },
  th: { padding: 12, textAlign: 'center', borderBottom: '2px solid #e0e0e0', background: '#f8f9fa', fontWeight: 600, color: '#495057', fontSize: 13 },
  td: { padding: 12, textAlign: 'center', borderBottom: '1px solid #e0e0e0', fontSize: 13 },
  actBtn: { padding: '4px 8px', background: '#6c757d', color: 'white', border: 'none', borderRadius: 3, cursor: 'pointer', fontSize: 11 },
  label: { display: 'block', marginBottom: 5, fontWeight: 500, color: '#2c3e50' },
  input: { width: '100%', padding: 10, border: '1px solid #ddd', borderRadius: 6, fontSize: 14, outline: 'none' },
  cancelBtn: { padding: '10px 20px', background: '#6c757d', color: 'white', border: 'none', borderRadius: 6, cursor: 'pointer' },
  submitBtn: { padding: '10px 20px', background: '#5b6abf', color: 'white', border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 13, fontWeight: 500 },
}
