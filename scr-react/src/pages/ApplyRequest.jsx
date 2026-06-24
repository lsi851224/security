import { useState } from 'react'
import { submitRequest } from '../services/api'
import { IS_DEV } from '../services/config'

const ACCOUNT_RE = /^\d{12}$/
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

export default function ApplyRequest() {
  const [form, setForm] = useState({
    customerName: '', customerCompany: '', customerEmail: '', customerPhone: '', memo: '',
  })
  const [accountList, setAccountList] = useState([])  // 추가된 계정 ID 목록
  const [accInput, setAccInput] = useState('')        // 현재 입력 중인 계정 ID
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const addAccount = () => {
    const id = accInput.trim()
    if (!ACCOUNT_RE.test(id)) { setError('계정 ID는 12자리 숫자여야 합니다.'); return }
    if (accountList.includes(id)) { setError('이미 추가된 계정입니다.'); return }
    if (accountList.length >= 30) { setError('최대 30개까지 추가할 수 있습니다.'); return }
    setAccountList(prev => [...prev, id])
    setAccInput('')
    setError('')
  }
  const removeAccount = (id) => setAccountList(prev => prev.filter(a => a !== id))
  const onAccKeyDown = (e) => { if (e.key === 'Enter') { e.preventDefault(); addAccount() } }

  const validate = () => {
    if (!form.customerName.trim()) return '신청자 이름을 입력해주세요.'
    if (!form.customerCompany.trim()) return '고객사명을 입력해주세요.'
    if (!EMAIL_RE.test(form.customerEmail)) return '올바른 이메일을 입력해주세요.'
    if (accountList.length === 0) return '점검 대상 AWS 계정을 1개 이상 추가해주세요.'
    return ''
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(''); setResult(null)
    const v = validate()
    if (v) { setError(v); return }
    setLoading(true)
    try {
      const payload = {
        source: 'fitcloud',
        customerName: form.customerName,
        customerCompany: form.customerCompany,
        customerEmail: form.customerEmail,
        customerPhone: form.customerPhone,
        memo: form.memo,
        accountIds: accountList,
        idempotencyKey: `apply-${Date.now()}`,
      }
      const r = await submitRequest(payload)
      setResult(r)
    } catch (err) {
      setError(err.message || '신청 제출에 실패했습니다.')
    } finally {
      setLoading(false)
    }
  }

  if (result) {
    return (
      <div style={s.page}>
        <div style={s.card}>
          <div style={{ textAlign: 'center', padding: '20px 0' }}>
            <div style={{ fontSize: 44, marginBottom: 10 }}>✅</div>
            <h2 style={{ fontSize: 18, color: '#333', margin: '0 0 8px' }}>신청이 접수되었습니다</h2>
            <p style={{ color: '#666', fontSize: 13, lineHeight: 1.7 }}>
              관리자 승인 후 점검이 진행됩니다.<br />
              접수 번호: <strong>{result.requestId}</strong><br />
              점검 대상 계정: <strong>{result.accountCount}개</strong>
            </p>
            <button onClick={() => { setResult(null); setAccountList([]); setAccInput('') }} style={s.btn}>새 신청 작성</button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div style={s.page}>
      {IS_DEV && <div style={s.devBanner}>🛠 개발 테스트 페이지</div>}
      <div style={s.card}>
        <div style={s.header}>
          <img src="/scr-logo.png" alt="SCR" style={{ height: 34, objectFit: 'contain' }} />
          <div>
            <h1 style={{ fontSize: 18, color: '#333', margin: 0 }}>SCR 보안 점검 신청</h1>
            <p style={{ fontSize: 12, color: '#999', margin: '2px 0 0' }}>Saltware SCR 프레임워크(KISA ISMS-P 2023) 기반 AWS 보안 점검을 신청합니다.</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} style={{ padding: 24 }}>
          <Section title="신청자 정보">
            <Field label="신청자 이름" required><input style={s.input} value={form.customerName} onChange={e => set('customerName', e.target.value)} placeholder="홍길동" /></Field>
            <Field label="고객사명" required><input style={s.input} value={form.customerCompany} onChange={e => set('customerCompany', e.target.value)} placeholder="ABC 주식회사" /></Field>
            <Field label="이메일 (결과 통보)" required><input style={s.input} type="email" value={form.customerEmail} onChange={e => set('customerEmail', e.target.value)} placeholder="hong@example.com" /></Field>
            <Field label="연락처"><input style={s.input} value={form.customerPhone} onChange={e => set('customerPhone', e.target.value)} placeholder="010-1234-5678" /></Field>
          </Section>

          <Section title="점검 대상 AWS 계정">
            <p style={{ fontSize: 12, color: '#888', margin: '0 0 10px', lineHeight: 1.6 }}>
              점검할 AWS 계정 ID(12자리)를 입력하고 "추가"를 누르세요. 여러 계정을 한 번에 신청할 수 있습니다.
            </p>
            <div style={{ display: 'flex', gap: 8 }}>
              <input
                style={{ ...s.input, flex: 1 }}
                value={accInput}
                onChange={e => setAccInput(e.target.value.replace(/\D/g, '').slice(0, 12))}
                onKeyDown={onAccKeyDown}
                placeholder="계정 ID 12자리 (예: REDACTED_ACCOUNT_ID)"
              />
              <button type="button" onClick={addAccount} style={s.addBtn}>추가</button>
            </div>
            {accountList.length > 0 && (
              <div style={{ marginTop: 12 }}>
                <div style={{ fontSize: 12, color: '#666', marginBottom: 6 }}>추가된 계정 ({accountList.length}개)</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {accountList.map(id => (
                    <span key={id} style={s.chip}>
                      {id}
                      <button type="button" onClick={() => removeAccount(id)} style={s.chipClose}>×</button>
                    </span>
                  ))}
                </div>
              </div>
            )}
          </Section>

          <Section title="요청사항">
            <Field label="메모"><textarea style={{ ...s.input, minHeight: 70, resize: 'vertical' }} value={form.memo} onChange={e => set('memo', e.target.value)} placeholder="분기 보안 점검 요청 등" /></Field>
          </Section>

          {error && <div style={s.error}>{error}</div>}
          <button type="submit" disabled={loading} style={{ ...s.btn, width: '100%', opacity: loading ? 0.6 : 1 }}>
            {loading ? '제출 중...' : '점검 신청하기'}
          </button>
        </form>
      </div>
    </div>
  )
}

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: 20 }}>
      <h3 style={{ fontSize: 13, color: '#5b6abf', fontWeight: 600, margin: '0 0 10px', paddingBottom: 6, borderBottom: '1px solid #eee' }}>{title}</h3>
      {children}
    </div>
  )
}

function Field({ label, required, hint, children }) {
  return (
    <div style={{ marginBottom: 12 }}>
      <label style={{ display: 'block', fontSize: 12, fontWeight: 500, color: '#555', marginBottom: 4 }}>
        {label} {required && <span style={{ color: '#e74c3c' }}>*</span>}
        {hint && <span style={{ color: '#aaa', fontWeight: 400, marginLeft: 6 }}>{hint}</span>}
      </label>
      {children}
    </div>
  )
}

const s = {
  page: { minHeight: '100vh', background: '#f0f2f5', display: 'flex', justifyContent: 'center', alignItems: 'flex-start', padding: '40px 16px' },
  card: { width: '100%', maxWidth: 560, background: '#fff', borderRadius: 10, border: '1px solid #e8e8ec', overflow: 'hidden', boxShadow: '0 2px 12px rgba(0,0,0,0.05)' },
  header: { display: 'flex', alignItems: 'center', gap: 12, padding: '20px 24px', borderBottom: '1px solid #f0f0f4' },
  input: { width: '100%', padding: '9px 11px', border: '1px solid #ddd', borderRadius: 5, fontSize: 13, outline: 'none', boxSizing: 'border-box', background: '#fff' },
  btn: { marginTop: 8, padding: '11px 20px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 5, fontSize: 14, fontWeight: 600, cursor: 'pointer' },
  addBtn: { padding: '9px 18px', background: '#5b6abf', color: '#fff', border: 'none', borderRadius: 5, fontSize: 13, fontWeight: 500, cursor: 'pointer', whiteSpace: 'nowrap' },
  chip: { display: 'inline-flex', alignItems: 'center', gap: 6, padding: '5px 12px', background: '#eef0fb', color: '#5b6abf', borderRadius: 8, fontSize: 13, fontWeight: 500, border: '1px solid #dfe3f7' },
  chipClose: { background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer', fontSize: 15, fontWeight: 700, padding: 0, lineHeight: 1 },
  error: { background: '#fef2f2', border: '1px solid #fecaca', color: '#dc2626', fontSize: 13, padding: '10px 12px', borderRadius: 5, marginBottom: 12 },
  devBanner: { position: 'fixed', top: 0, left: '50%', transform: 'translateX(-50%)', zIndex: 10, background: '#f59e0b', color: '#fff', fontSize: 11, fontWeight: 600, padding: '2px 12px', borderRadius: '0 0 4px 4px', letterSpacing: 0.5 },
}
