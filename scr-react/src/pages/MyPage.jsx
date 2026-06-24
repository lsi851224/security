import { useState } from 'react'
import Layout from '../components/Layout'
import Notification from '../components/Notification'
import Spinner from '../components/Spinner'
import { useAuth } from '../contexts/AuthContext'
import { changePassword } from '../services/auth'

export default function MyPage() {
  const { username } = useAuth()
  const [currentPw, setCurrentPw] = useState('')
  const [newPw, setNewPw] = useState('')
  const [confirmPw, setConfirmPw] = useState('')
  const [loading, setLoading] = useState(false)
  const [notification, setNotification] = useState(null)

  const notify = (msg, type = 'info') => setNotification({ message: msg, type, key: Date.now() })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (newPw !== confirmPw) { notify('새 비밀번호가 일치하지 않습니다.', 'error'); return }
    if (newPw.length < 8) { notify('비밀번호는 최소 8자 이상이어야 합니다.', 'error'); return }
    if (currentPw === newPw) { notify('현재 비밀번호와 다른 비밀번호를 입력해주세요.', 'error'); return }

    setLoading(true)
    try {
      await changePassword(currentPw, newPw)
      notify('비밀번호가 변경되었습니다.', 'success')
      setCurrentPw(''); setNewPw(''); setConfirmPw('')
    } catch (err) {
      const msg = err.message || '비밀번호 변경에 실패했습니다.'
      if (msg.includes('Incorrect')) notify('현재 비밀번호가 올바르지 않습니다.', 'error')
      else if (msg.includes('policy')) notify('비밀번호 정책을 만족하지 않습니다. (대소문자, 숫자, 특수문자 포함)', 'error')
      else notify(msg, 'error')
    } finally {
      setLoading(false)
    }
  }

  const pwStrength = (pw) => {
    if (!pw) return null
    let score = 0
    if (pw.length >= 8) score++
    if (/[a-z]/.test(pw)) score++
    if (/[A-Z]/.test(pw)) score++
    if (/[0-9]/.test(pw)) score++
    if (/[^a-zA-Z0-9]/.test(pw)) score++
    const labels = ['매우 약함', '약함', '보통', '강함', '매우 강함']
    const colors = ['#e74c3c', '#e67e22', '#f1c40f', '#2ecc71', '#27ae60']
    return { score, label: labels[score - 1] || '입력 필요', color: colors[score - 1] || '#ccc' }
  }

  const strength = pwStrength(newPw)

  return (
    <Layout title="My Page">
      {notification && <Notification key={notification.key} message={notification.message} type={notification.type} onClose={() => setNotification(null)} />}

      <div style={{ maxWidth: 500 }}>
        {/* 사용자 정보 */}
        <div style={s.card}>
          <div style={s.cardHeader}><h3 style={s.cardTitle}>내 정보</h3></div>
          <div style={{ padding: 20 }}>
            <div style={s.infoRow}>
              <span style={s.infoLabel}>이메일</span>
              <span style={s.infoValue}>{username}</span>
            </div>
          </div>
        </div>

        {/* 비밀번호 변경 */}
        <div style={{ ...s.card, marginTop: 20 }}>
          <div style={s.cardHeader}><h3 style={s.cardTitle}>비밀번호 변경</h3></div>
          <form onSubmit={handleSubmit} style={{ padding: 20 }}>
            <div style={s.formGroup}>
              <label style={s.label}>현재 비밀번호</label>
              <input type="password" value={currentPw} onChange={e => setCurrentPw(e.target.value)} required style={s.input} />
            </div>
            <div style={s.formGroup}>
              <label style={s.label}>새 비밀번호</label>
              <input type="password" value={newPw} onChange={e => setNewPw(e.target.value)} required style={s.input} />
              <small style={s.hint}>최소 8자, 대소문자, 숫자, 특수문자 포함</small>
              {strength && (
                <div style={{ marginTop: 6 }}>
                  <div style={{ height: 4, background: '#eee', borderRadius: 2, overflow: 'hidden' }}>
                    <div style={{ width: `${strength.score * 20}%`, height: '100%', background: strength.color, transition: 'all 0.3s' }} />
                  </div>
                  <span style={{ fontSize: 11, color: strength.color, fontWeight: 500 }}>{strength.label}</span>
                </div>
              )}
            </div>
            <div style={s.formGroup}>
              <label style={s.label}>새 비밀번호 확인</label>
              <input type="password" value={confirmPw} onChange={e => setConfirmPw(e.target.value)} required style={s.input} />
              {confirmPw && newPw !== confirmPw && <small style={{ color: '#e74c3c', fontSize: 11 }}>비밀번호가 일치하지 않습니다.</small>}
            </div>
            <button type="submit" disabled={loading} style={{ ...s.btn, ...(loading ? { opacity: 0.6 } : {}) }}>
              {loading ? <><Spinner size={14} color="#fff" label="" /> 변경 중</> : '비밀번호 변경'}
            </button>
          </form>
        </div>
      </div>
    </Layout>
  )
}

const s = {
  card: { background: '#fff', borderRadius: 8, border: '1px solid #e8e8ec', overflow: 'hidden' },
  cardHeader: { padding: '14px 20px', borderBottom: '1px solid #f0f0f4' },
  cardTitle: { margin: 0, fontSize: 14, fontWeight: 600, color: '#333' },
  infoRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 0' },
  infoLabel: { fontSize: 13, fontWeight: 500, color: '#888' },
  infoValue: { fontSize: 13, color: '#333' },
  formGroup: { marginBottom: 16 },
  label: { display: 'block', marginBottom: 4, fontSize: 12, fontWeight: 500, color: '#555' },
  input: { width: '100%', padding: '10px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, outline: 'none' },
  hint: { color: '#999', fontSize: 11, marginTop: 4, display: 'block' },
  btn: { padding: '10px 24px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 4, fontSize: 13, fontWeight: 500, cursor: 'pointer' },
}
