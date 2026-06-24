import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { authenticateUser, completeNewPassword, isAuthenticated, forgotPassword, confirmForgotPassword } from '../services/auth'
import { useAuth } from '../contexts/AuthContext'
import { IS_DEV } from '../services/config'
import Spinner from '../components/Spinner'

export default function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [newPw, setNewPw] = useState('')
  const [confirmPw, setConfirmPw] = useState('')
  const [needsNewPw, setNeedsNewPw] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [forgotMode, setForgotMode] = useState(false) // 'email' | 'code' | false
  const [forgotEmail, setForgotEmail] = useState('')
  const [forgotCode, setForgotCode] = useState('')
  const [forgotNewPw, setForgotNewPw] = useState('')
  const navigate = useNavigate()
  const auth = useAuth()

  if (isAuthenticated()) {
    navigate('/', { replace: true })
    return null
  }

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await authenticateUser(username, password)
      auth.refresh()
      navigate('/')
    } catch (err) {
      if (err.code === 'NewPasswordRequired') {
        setNeedsNewPw(true)
      } else {
        setError(err.message || '로그인에 실패했습니다.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleChangePw = async (e) => {
    e.preventDefault()
    if (newPw !== confirmPw) { setError('비밀번호가 일치하지 않습니다.'); return }
    setLoading(true)
    setError('')
    try {
      await completeNewPassword(newPw)
      auth.refresh()
      navigate('/')
    } catch (err) {
      setError(err.message || '비밀번호 변경에 실패했습니다.')
    } finally {
      setLoading(false)
    }
  }

  const handleForgotSend = async (e) => {
    e.preventDefault()
    if (!forgotEmail) { setError('이메일을 입력해주세요.'); return }
    setLoading(true); setError(''); setSuccess('')
    try {
      await forgotPassword(forgotEmail)
      setForgotMode('code')
      setSuccess('인증 코드가 이메일로 발송되었습니다.')
    } catch (err) {
      if (err.code === 'UserNotFoundException') setError('등록되지 않은 이메일입니다.')
      else if (err.code === 'LimitExceededException') setError('요청 횟수를 초과했습니다. 잠시 후 다시 시도해주세요.')
      else setError(err.message || '인증 코드 발송에 실패했습니다.')
    } finally { setLoading(false) }
  }

  const handleForgotConfirm = async (e) => {
    e.preventDefault()
    if (!forgotCode || !forgotNewPw) { setError('인증 코드와 새 비밀번호를 입력해주세요.'); return }
    setLoading(true); setError(''); setSuccess('')
    try {
      await confirmForgotPassword(forgotEmail, forgotCode, forgotNewPw)
      setSuccess('비밀번호가 변경되었습니다. 새 비밀번호로 로그인해주세요.')
      setForgotMode(false); setForgotEmail(''); setForgotCode(''); setForgotNewPw('')
    } catch (err) {
      if (err.code === 'CodeMismatchException') setError('인증 코드가 올바르지 않습니다.')
      else if (err.code === 'InvalidPasswordException') setError('비밀번호 정책을 만족하지 않습니다. (대소문자, 숫자, 특수문자 포함 8자 이상)')
      else setError(err.message || '비밀번호 변경에 실패했습니다.')
    } finally { setLoading(false) }
  }

  return (
    <div style={s.page}>
      {IS_DEV && (
        <div style={s.devBanner}>🛠 개발 테스트 페이지</div>
      )}
      {/* 배경 패턴 SVG */}
      <svg style={s.bgPattern} viewBox="0 0 1200 800" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
            <circle cx="30" cy="30" r="1.5" fill="#c8c8d0" opacity="0.5" />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#grid)" />
        {/* 연결선 */}
        {[
          [100,150,200,250], [200,250,350,200], [350,200,400,350], [400,350,300,450],
          [300,450,150,400], [150,400,100,150], [700,100,850,180], [850,180,900,320],
          [900,320,800,400], [800,400,700,350], [700,350,700,100], [500,500,650,550],
          [650,550,750,650], [750,650,600,700], [600,700,500,600], [500,600,500,500],
          [950,450,1050,500], [1050,500,1100,600], [1100,600,1000,650], [1000,650,950,550],
          [150,600,250,650], [250,650,300,720], [300,720,200,750],
        ].map(([x1,y1,x2,y2], i) => (
          <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#d0d0d8" strokeWidth="0.5" opacity="0.4" />
        ))}
        {/* 노드 */}
        {[
          [100,150],[200,250],[350,200],[400,350],[300,450],[150,400],
          [700,100],[850,180],[900,320],[800,400],[700,350],
          [500,500],[650,550],[750,650],[600,700],[500,600],
          [950,450],[1050,500],[1100,600],[1000,650],[950,550],
          [150,600],[250,650],[300,720],[200,750],
        ].map(([cx,cy], i) => (
          <circle key={i} cx={cx} cy={cy} r="3" fill="#c0c0cc" opacity="0.35" />
        ))}
      </svg>

      <div style={s.container}>
        {/* 로고 */}
        <div style={s.logoArea}>
          <img src="/saltware-logo-dark.png" alt="Saltware" style={{ height: 20, objectFit: 'contain' }} />
          <div style={{ width: 1, height: 28, background: 'rgba(0,0,0,0.12)', margin: '0 10px' }} />
          <img src="/scr-logo.png" alt="SCR" style={{ height: 29, objectFit: 'contain' }} />
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginLeft: 0 }}>
            <span style={{ fontSize: 18, fontWeight: 700, color: '#4a5abb', letterSpacing: 1.5, lineHeight: 1.2 }}>SCR</span>
            <span style={{ fontSize: 7, color: '#7a8bbf', letterSpacing: 0.3 }}>Security Compliance Review</span>
          </div>
        </div>


        <p style={s.subtitle}>
          {forgotMode === 'email' ? '비밀번호 찾기' : forgotMode === 'code' ? '인증 코드 확인' : needsNewPw ? '새 비밀번호를 설정해주세요' : 'Sign In To SCR Automation Platform'}
        </p>

        {forgotMode === 'email' ? (
          <form onSubmit={handleForgotSend} style={s.form}>
            <p style={{ fontSize: 12, color: '#666', marginBottom: 12 }}>등록된 이메일 주소로 인증 코드를 보내드립니다.</p>
            <input type="email" value={forgotEmail} onChange={e => setForgotEmail(e.target.value)} placeholder="e-mail" required style={s.input} />
            <button type="submit" disabled={loading} style={s.btn}>{loading ? '발송 중...' : '인증 코드 발송'}</button>
            <div style={{ textAlign: 'center', marginTop: 16 }}>
              <button type="button" onClick={() => { setForgotMode(false); setError(''); setSuccess('') }} style={s.linkBtn}>← 로그인으로 돌아가기</button>
            </div>
          </form>
        ) : forgotMode === 'code' ? (
          <form onSubmit={handleForgotConfirm} style={s.form}>
            <p style={{ fontSize: 12, color: '#666', marginBottom: 12 }}>{forgotEmail}로 발송된 인증 코드를 입력해주세요.</p>
            <input type="text" value={forgotCode} onChange={e => setForgotCode(e.target.value)} placeholder="인증 코드" required style={s.input} />
            <input type="password" value={forgotNewPw} onChange={e => setForgotNewPw(e.target.value)} placeholder="새 비밀번호" required style={s.input} />
            <small style={s.hint}>최소 8자, 대소문자, 숫자, 특수문자 포함</small>
            <button type="submit" disabled={loading} style={s.btn}>{loading ? '변경 중...' : '비밀번호 변경'}</button>
            <div style={{ textAlign: 'center', marginTop: 16 }}>
              <button type="button" onClick={() => { setForgotMode(false); setError(''); setSuccess('') }} style={s.linkBtn}>← 로그인으로 돌아가기</button>
            </div>
          </form>
        ) : !needsNewPw ? (
          <form onSubmit={handleLogin} style={s.form}>
            <input
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              placeholder="e-mail"
              required
              style={s.input}
            />
            <input
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="Password"
              required
              style={s.input}
            />
            <div style={{ textAlign: 'right', marginTop: 8 }}>
              <button type="button" onClick={() => { setForgotMode('email'); setError(''); setSuccess('') }} style={s.linkBtn}>비밀번호 찾기</button>
            </div>
            <button type="submit" disabled={loading} style={s.btn}>
              {loading ? <><Spinner size={14} color="#fff" label="" /> Signing In</> : 'Sign In'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleChangePw} style={s.form}>
            <input
              type="password"
              value={newPw}
              onChange={e => setNewPw(e.target.value)}
              placeholder="New Password"
              required
              style={s.input}
            />
            <small style={s.hint}>최소 8자, 대소문자, 숫자, 특수문자 포함</small>
            <input
              type="password"
              value={confirmPw}
              onChange={e => setConfirmPw(e.target.value)}
              placeholder="Confirm Password"
              required
              style={s.input}
            />
            <button type="submit" disabled={loading} style={s.btn}>
              {loading ? <><Spinner size={14} color="#fff" label="" /> 변경 중</> : '비밀번호 변경'}
            </button>
          </form>
        )}

        {success && <div style={s.success}>{success}</div>}
        {error && <div style={s.error}>{error}</div>}

        <p style={s.footer}>본 시스템은 Chrome 브라우저에 최적화 되어있습니다.</p>
      </div>
    </div>
  )
}

const s = {
  page: {
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    minHeight: '100vh',
    background: '#f4f4f8',
    position: 'relative',
    overflow: 'hidden',
  },
  bgPattern: {
    position: 'absolute',
    top: 0,
    left: 0,
    width: '100%',
    height: '100%',
    pointerEvents: 'none',
    opacity: 0.7,
  },
  container: {
    position: 'relative',
    zIndex: 1,
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    width: 380,
  },
  logoArea: {
    display: 'flex',
    alignItems: 'center',
    gap: 3,
    marginBottom: 16,
  },
  devBanner: {
    position: 'fixed', top: 0, left: '50%', transform: 'translateX(-50%)', zIndex: 10,
    background: '#f59e0b', color: '#fff', fontSize: 11, fontWeight: 600,
    padding: '2px 12px', borderRadius: '0 0 4px 4px', letterSpacing: 0.5,
  },
  logoIcon: {
    fontSize: 36,
  },
  logoText: {
    display: 'flex',
    flexDirection: 'column',
  },
  logoMain: {
    fontSize: 28,
    fontWeight: 700,
    color: '#4a5abb',
    letterSpacing: 2,
  },
  logoSub: {
    fontSize: 11,
    color: '#7a8bbf',
    letterSpacing: 0.5,
  },
  subtitle: {
    color: '#555',
    fontSize: 14,
    marginBottom: 32,
    letterSpacing: 0.3,
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    width: '100%',
    gap: 0,
  },
  input: {
    width: '100%',
    padding: '14px 16px',
    border: 'none',
    borderBottom: '1px solid #ddd',
    fontSize: 14,
    outline: 'none',
    background: 'transparent',
    color: '#333',
    transition: 'border-color 0.3s',
  },
  hint: {
    color: '#999',
    fontSize: 11,
    marginTop: 4,
    marginBottom: 8,
  },
  btn: {
    marginTop: 24,
    padding: '12px 0',
    background: '#5b6abf',
    color: 'white',
    border: 'none',
    borderRadius: 4,
    fontSize: 14,
    fontWeight: 500,
    cursor: 'pointer',
    letterSpacing: 0.5,
    transition: 'background 0.2s',
    width: 140,
    alignSelf: 'center',
  },
  error: {
    color: '#e74c3c',
    fontSize: 13,
    marginTop: 16,
    textAlign: 'center',
  },
  success: {
    color: '#27ae60',
    fontSize: 13,
    marginTop: 16,
    textAlign: 'center',
  },
  linkBtn: {
    background: 'none',
    border: 'none',
    color: '#5b6abf',
    fontSize: 12,
    cursor: 'pointer',
    padding: 0,
  },
  footer: {
    color: '#aaa',
    fontSize: 11,
    marginTop: 24,
    textAlign: 'center',
  },
}
