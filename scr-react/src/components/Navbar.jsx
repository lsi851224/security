import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function Navbar() {
  const location = useLocation()
  const { username, isAdmin, logout } = useAuth()

  const links = [
    { to: '/', icon: '📊', label: '점검 대시보드' },
    { to: '/accounts', icon: '🏢', label: '점검 계정' },
    { to: '/schedule', icon: '📅', label: '스케줄 관리', adminOnly: true },
    { to: '/admin', icon: '👥', label: '사용자 관리', adminOnly: true },
  ]

  return (
    <nav style={s.navbar}>
      <div style={s.container}>
        <div style={s.brand}>SCR 보안 점검</div>
        <div style={s.menu}>
          {links.filter(l => !l.adminOnly || isAdmin).map(l => (
            <Link key={l.to} to={l.to} style={{ ...s.link, ...(location.pathname === l.to ? s.active : {}) }}>
              <span style={{ fontSize: 18 }}>{l.icon}</span>
              <span style={{ fontSize: 14 }}>{l.label}</span>
            </Link>
          ))}
        </div>
        <div style={s.user}>
          <span style={s.uname}>{username}</span>
          <button style={s.logoutBtn} onClick={logout}>로그아웃</button>
        </div>
      </div>
    </nav>
  )
}

const s = {
  navbar: { background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', boxShadow: '0 2px 10px rgba(0,0,0,0.1)', position: 'sticky', top: 0, zIndex: 100 },
  container: { maxWidth: 1400, margin: '0 auto', padding: '0 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 60 },
  brand: { fontSize: 20, fontWeight: 700, color: 'white' },
  menu: { display: 'flex', gap: 10, flex: 1, justifyContent: 'center' },
  link: { display: 'flex', alignItems: 'center', gap: 8, padding: '10px 20px', color: 'rgba(255,255,255,0.9)', textDecoration: 'none', borderRadius: 8, fontWeight: 500 },
  active: { background: 'rgba(255,255,255,0.25)', color: 'white', fontWeight: 600 },
  user: { display: 'flex', alignItems: 'center', gap: 15 },
  uname: { color: 'white', fontWeight: 500, fontSize: 14 },
  logoutBtn: { padding: '8px 16px', background: 'rgba(255,255,255,0.2)', color: 'white', border: '1px solid rgba(255,255,255,0.3)', borderRadius: 6, cursor: 'pointer', fontSize: 13, fontWeight: 500 },
}
