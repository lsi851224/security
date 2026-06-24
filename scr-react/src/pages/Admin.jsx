import { useState, useEffect, useCallback } from 'react'
import Layout from '../components/Layout'
import Modal from '../components/Modal'
import StatusBadge from '../components/StatusBadge'
import Notification from '../components/Notification'
import ActionDropdown from '../components/ActionDropdown'
import { loadUsers, createUser, deleteUser as apiDeleteUser, setUserPassword, resetUserPassword, promoteUser, toggleUserEnabled } from '../services/api'

export default function Admin() {
  const [users, setUsers] = useState([])
  const [filtered, setFiltered] = useState([])
  const [search, setSearch] = useState('')
  const [groupFilter, setGroupFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [notification, setNotification] = useState(null)

  // 모달
  const [userModal, setUserModal] = useState(false)
  const [pwModal, setPwModal] = useState(null)
  const [newUser, setNewUser] = useState({ email: '', group: 'user' })
  const [newPw, setNewPw] = useState('')
  const [confirmPw, setConfirmPw] = useState('')

  const notify = useCallback((msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() }), [])

  const doLoad = useCallback(async () => {
    try {
      const data = await loadUsers()
      setUsers(data || [])
    } catch (e) { notify('사용자 목록 로드 실패: ' + e.message, 'error') }
  }, [notify])

  useEffect(() => { doLoad() }, [doLoad])

  useEffect(() => {
    let f = users
    if (search) { const s = search.toLowerCase(); f = f.filter(u => u.username.toLowerCase().includes(s) || (u.email || '').toLowerCase().includes(s)) }
    if (groupFilter) f = f.filter(u => u.groups?.includes(groupFilter))
    if (statusFilter) f = f.filter(u => u.status === statusFilter)
    setFiltered(f)
  }, [users, search, groupFilter, statusFilter])

  const handleCreate = async (e) => {
    e.preventDefault()
    try {
      await createUser(newUser)
      notify('사용자가 추가되었습니다. 임시 비밀번호가 이메일로 전송되었습니다.', 'success')
      setUserModal(false)
      setNewUser({ email: '', group: 'user' })
      doLoad()
    } catch (e) { notify('사용자 추가 실패: ' + e.message, 'error') }
  }

  const handleSetPw = async (e) => {
    e.preventDefault()
    if (newPw !== confirmPw) { notify('비밀번호가 일치하지 않습니다.', 'error'); return }
    if (newPw.length < 8) { notify('비밀번호는 최소 8자 이상이어야 합니다.', 'error'); return }
    try {
      await setUserPassword(pwModal, newPw)
      notify(`${pwModal} 비밀번호가 설정되었습니다.`, 'success')
      setPwModal(null); setNewPw(''); setConfirmPw('')
      doLoad()
    } catch (e) { notify('비밀번호 설정 실패: ' + e.message, 'error') }
  }

  const handleAction = async (action, username, extra) => {
    try {
      if (action === 'delete') {
        if (!confirm(`${username} 사용자를 삭제하시겠습니까?`)) return
        await apiDeleteUser(username); notify('삭제되었습니다.', 'success')
      } else if (action === 'reset') {
        if (!confirm(`${username} 비밀번호를 재설정하시겠습니까?`)) return
        await resetUserPassword(username); notify('비밀번호 재설정 이메일이 전송되었습니다.', 'success')
      } else if (action === 'promote') {
        if (!confirm(`${username}을 관리자로 승격하시겠습니까?`)) return
        await promoteUser(username); notify('관리자로 승격되었습니다.', 'success')
      } else if (action === 'toggle') {
        await toggleUserEnabled(username, extra); notify(`사용자가 ${extra ? '활성화' : '비활성화'}되었습니다.`, 'success')
      }
      doLoad()
    } catch (e) { notify(`작업 실패: ${e.message}`, 'error') }
  }

  const getStatusDisplay = (user) => {
    if (!user.enabled) return { text: '🚫 비활성화됨', cls: 'disabled' }
    if (user.status === 'CONFIRMED') return { text: '✅ 활성', cls: 'confirmed' }
    if (user.status === 'FORCE_CHANGE_PASSWORD') return { text: '⚠️ 비밀번호 변경 필요', cls: 'pending' }
    return { text: user.status, cls: 'disabled' }
  }

  return (
    <div style={{ minHeight: '100vh', background: '#f5f7fa' }}>
      <Layout title="사용자 관리">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

      <div style={s.container}>
        <div style={s.card}>
          <div style={s.cardHeader}>
            <h2 style={{ margin: 0, color: '#2c3e50', fontSize: 18 }}>사용자 관리</h2>
            <button style={s.primaryBtn} onClick={() => setUserModal(true)}>사용자 추가</button>
          </div>

          <div style={s.filterSection}>
            <input placeholder="🔍 사용자명 또는 이메일 검색..." value={search} onChange={e => setSearch(e.target.value)} style={s.searchInput} />
            <select value={groupFilter} onChange={e => setGroupFilter(e.target.value)} style={s.filterSelect}><option value="">전체 그룹</option><option value="admin">관리자</option><option value="user">일반 사용자</option></select>
            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)} style={s.filterSelect}><option value="">전체 상태</option><option value="CONFIRMED">활성</option><option value="FORCE_CHANGE_PASSWORD">비밀번호 변경 필요</option></select>
          </div>

          <div style={{ overflowX: 'auto', minHeight: 800 }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr>
                <th style={s.th}>사용자명</th><th style={s.th}>이메일</th><th style={s.th}>그룹</th><th style={s.th}>상태</th><th style={s.th}>최근 로그인</th><th style={s.th}>작업</th>
              </tr></thead>
              <tbody>
                {filtered.length === 0 ? (
                  <tr><td colSpan={6} style={{ textAlign: 'center', padding: 40, color: '#999' }}>사용자가 없습니다.</td></tr>
                ) : filtered.map(u => {
                  const st = getStatusDisplay(u)
                  const isAdm = u.groups?.includes('admin')
                  return (
                    <tr key={u.username}>
                      <td style={s.td}><strong>{u.username}</strong></td>
                      <td style={s.td}>{u.email || '-'}</td>
                      <td style={s.td}><StatusBadge status={isAdm ? '👑 admin' : (u.groups?.join(', ') || '없음')} /></td>
                      <td style={s.td}><span style={{ ...s.badge, background: st.cls === 'confirmed' ? '#d4edda' : st.cls === 'pending' ? '#fff3cd' : '#f8d7da', color: st.cls === 'confirmed' ? '#155724' : st.cls === 'pending' ? '#856404' : '#721c24' }}>{st.text}</span></td>
                      <td style={s.td}>{u.lastLogin ? new Date(u.lastLogin).toLocaleString('ko-KR', { timeZone: 'Asia/Seoul' }) : '-'}</td>
                      <td style={s.td}>
                        <ActionDropdown items={[
                          ...(!isAdm ? [{ label: '👑 관리자 승격', onClick: () => handleAction('promote', u.username) }] : []),
                          { label: '🔑 비밀번호 직접 설정', onClick: () => { setPwModal(u.username); setNewPw(''); setConfirmPw('') } },
                          { label: '📧 비밀번호 재설정 (이메일)', onClick: () => handleAction('reset', u.username) },
                          { label: u.enabled ? '🚫 비활성화' : '✅ 활성화', onClick: () => handleAction('toggle', u.username, !u.enabled) },
                          { label: '🗑️ 삭제', onClick: () => handleAction('delete', u.username), danger: true },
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

      {/* 사용자 추가 모달 */}
      <Modal open={userModal} onClose={() => setUserModal(false)} title="사용자 추가">
        <form onSubmit={handleCreate}>
          <div style={{ marginBottom: 15 }}><label style={s.label}>이메일 *</label><input type="email" value={newUser.email} onChange={e => setNewUser({ ...newUser, email: e.target.value })} required style={s.input} placeholder="user@example.com" /><small style={{ color: '#7f8c8d' }}>임시 비밀번호가 이메일로 전송됩니다</small></div>
          <div style={{ marginBottom: 15 }}><label style={s.label}>그룹 *</label><select value={newUser.group} onChange={e => setNewUser({ ...newUser, group: e.target.value })} style={s.input}><option value="user">일반 사용자</option><option value="admin">관리자</option></select></div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
            <button type="button" onClick={() => setUserModal(false)} style={s.cancelBtn}>취소</button>
            <button type="submit" style={s.submitBtn}>저장</button>
          </div>
        </form>
      </Modal>

      {/* 비밀번호 설정 모달 */}
      <Modal open={!!pwModal} onClose={() => setPwModal(null)} title="비밀번호 직접 설정">
        <form onSubmit={handleSetPw}>
          <div style={{ marginBottom: 15 }}><label style={s.label}>새 비밀번호 *</label><input type="password" value={newPw} onChange={e => setNewPw(e.target.value)} required style={s.input} /><small style={{ color: '#7f8c8d' }}>최소 8자, 대소문자, 숫자, 특수문자 포함</small></div>
          <div style={{ marginBottom: 15 }}><label style={s.label}>비밀번호 확인 *</label><input type="password" value={confirmPw} onChange={e => setConfirmPw(e.target.value)} required style={s.input} /></div>
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
            <button type="button" onClick={() => setPwModal(null)} style={s.cancelBtn}>취소</button>
            <button type="submit" style={s.submitBtn}>비밀번호 설정</button>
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
  badge: { display: 'inline-block', padding: '4px 10px', borderRadius: 12, fontSize: 12, fontWeight: 500 },
  actBtn: { padding: '4px 8px', background: '#6c757d', color: 'white', border: 'none', borderRadius: 3, cursor: 'pointer', fontSize: 11 },
  label: { display: 'block', marginBottom: 5, fontWeight: 500, color: '#2c3e50' },
  input: { width: '100%', padding: 12, border: '2px solid #e1e8ed', borderRadius: 6, fontSize: 14, outline: 'none' },
  cancelBtn: { padding: '10px 20px', background: '#6c757d', color: 'white', border: 'none', borderRadius: 6, cursor: 'pointer' },
  submitBtn: { padding: '10px 20px', background: '#5b6abf', color: 'white', border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 13, fontWeight: 500 },
}
