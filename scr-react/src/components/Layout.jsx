import { useState, useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { IS_DEV } from '../services/config'

const menuGroups = [
  {
    label: 'SCAN',
    items: [
      { to: '/', icon: 'dashboard', label: 'Dashboard' },
      { to: '/accounts', icon: 'accounts', label: 'Accounts' },
      { to: '/schedule', icon: 'schedule', label: 'Schedule' },
    ],
  },
  {
    label: 'MANAGEMENT',
    items: [
      { to: '/requests', icon: 'requests', label: '점검 신청', adminOnly: true, devOnly: true },
      { to: '/admin', icon: 'users', label: 'Users', adminOnly: true },
      { to: '/mypage', icon: 'settings', label: 'My Page' },
    ],
  },
]

// 단색 라인 아이콘 (currentColor 상속 → 메뉴 활성/비활성 색 자동 적용)
const ICON_PATHS = {
  dashboard: 'M3.75 6A2.25 2.25 0 016 3.75h2.25A2.25 2.25 0 0110.5 6v2.25a2.25 2.25 0 01-2.25 2.25H6a2.25 2.25 0 01-2.25-2.25V6zM3.75 15.75A2.25 2.25 0 016 13.5h2.25a2.25 2.25 0 012.25 2.25V18a2.25 2.25 0 01-2.25 2.25H6A2.25 2.25 0 013.75 18v-2.25zM13.5 6a2.25 2.25 0 012.25-2.25H18A2.25 2.25 0 0120.25 6v2.25A2.25 2.25 0 0118 10.5h-2.25a2.25 2.25 0 01-2.25-2.25V6zM13.5 15.75a2.25 2.25 0 012.25-2.25H18a2.25 2.25 0 012.25 2.25V18A2.25 2.25 0 0118 20.25h-2.25A2.25 2.25 0 0113.5 18v-2.25z',
  accounts: 'M2.25 21h19.5M3.75 21V5.25A1.5 1.5 0 015.25 3.75h7.5a1.5 1.5 0 011.5 1.5V21M14.25 21V9.75a1.5 1.5 0 011.5-1.5h3a1.5 1.5 0 011.5 1.5V21M6.75 6.75h.008v.008H6.75V6.75zm0 3h.008v.008H6.75V9.75zm0 3h.008v.008H6.75v-.008zm3-6h.008v.008H9.75V6.75zm0 3h.008v.008H9.75V9.75zm0 3h.008v.008H9.75v-.008z',
  schedule: 'M6.75 3v2.25M17.25 3v2.25M3 18.75V7.5a2.25 2.25 0 012.25-2.25h13.5A2.25 2.25 0 0121 7.5v11.25m-18 0A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75m-18 0v-7.5A2.25 2.25 0 015.25 9h13.5A2.25 2.25 0 0121 11.25v7.5',
  requests: 'M2.25 13.5h3.86a2.25 2.25 0 012.012 1.244l.256.512a2.25 2.25 0 002.013 1.244h3.218a2.25 2.25 0 002.013-1.244l.256-.512a2.25 2.25 0 012.013-1.244h3.859M3 16.06V18a2.25 2.25 0 002.25 2.25h13.5A2.25 2.25 0 0021 18v-1.94M3 16.06l2.41-7.234A2.25 2.25 0 017.544 7.27h8.912a2.25 2.25 0 012.134 1.556L21 16.06',
  users: 'M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z',
  settings: 'M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.645.87.074.04.147.083.22.127.324.196.72.257 1.076.124l1.217-.456a1.125 1.125 0 011.37.49l1.296 2.247a1.125 1.125 0 01-.26 1.431l-1.004.827c-.292.24-.437.613-.43.992a7.723 7.723 0 010 .255c-.007.378.138.75.43.991l1.004.827c.424.35.534.955.26 1.43l-1.298 2.247a1.125 1.125 0 01-1.369.491l-1.217-.456c-.355-.133-.75-.072-1.076.124a6.47 6.47 0 01-.22.128c-.331.183-.581.495-.644.869l-.213 1.281c-.09.543-.56.94-1.11.94h-2.594c-.55 0-1.019-.398-1.11-.94l-.213-1.281c-.062-.374-.312-.686-.644-.87a6.52 6.52 0 01-.22-.127c-.325-.196-.72-.257-1.076-.124l-1.217.456a1.125 1.125 0 01-1.369-.49l-1.297-2.247a1.125 1.125 0 01.26-1.431l1.004-.827c.292-.24.437-.613.43-.992a6.932 6.932 0 010-.255c.007-.378-.138-.75-.43-.991l-1.004-.827a1.125 1.125 0 01-.26-1.43l1.297-2.247a1.125 1.125 0 011.37-.491l1.216.456c.356.133.751.072 1.076-.124.072-.044.146-.086.22-.128.332-.183.582-.495.644-.869l.214-1.28z',
}

function MenuIcon({ name }) {
  const d = ICON_PATHS[name]
  if (!d) return null
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={d} />
      {name === 'settings' && <circle cx="12" cy="12" r="3" />}
    </svg>
  )
}

function useIsMobile(breakpoint = 768) {
  const [isMobile, setIsMobile] = useState(window.innerWidth <= breakpoint)
  useEffect(() => {
    const handler = () => setIsMobile(window.innerWidth <= breakpoint)
    window.addEventListener('resize', handler)
    return () => window.removeEventListener('resize', handler)
  }, [breakpoint])
  return isMobile
}

export default function Layout({ children, title }) {
  const { username, isAdmin, logout } = useAuth()
  const location = useLocation()
  const isMobile = useIsMobile()
  const [menuOpen, setMenuOpen] = useState(false)
  const now = new Date()
  const dateStr = now.toLocaleDateString('ko-KR', { year: 'numeric', month: '2-digit', day: '2-digit' })
  const timeStr = now.toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' })

  // 페이지 이동 시 모바일 메뉴 닫기
  useEffect(() => { setMenuOpen(false) }, [location.pathname])

  const sidebarStyle = isMobile
    ? { ...s.sidebar, transform: menuOpen ? 'translateX(0)' : 'translateX(-100%)', transition: 'transform 0.25s ease' }
    : s.sidebar

  return (
    <div style={s.wrapper}>
      {/* 모바일 오버레이 */}
      {isMobile && menuOpen && (
        <div style={s.overlay} onClick={() => setMenuOpen(false)} />
      )}

      {/* 사이드바 */}
      <aside style={sidebarStyle}>
        <div style={s.logo}>
          <img src="/saltware-logo.png" alt="Saltware" style={{ height: 13, objectFit: 'contain', flexShrink: 0 }} />
          <div style={s.logoDivider} />
          <img src="/scr-logo.png" alt="SCR" style={{ height: 26, objectFit: 'contain', flexShrink: 0 }} />
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', minWidth: 0, marginLeft: -2 }}>
            <span style={{ fontSize: 13, fontWeight: 700, color: '#fff', letterSpacing: 0.5, lineHeight: 1.2 }}>SCR</span>
            <span style={{ fontSize: 5, color: '#9aa3b8', letterSpacing: 0, lineHeight: 1.1, textAlign: 'center', whiteSpace: 'normal', wordBreak: 'break-word' }}>Security Compliance Review</span>
          </div>
        </div>

        <nav style={s.nav}>
          {menuGroups.map(group => {
            const visibleItems = group.items.filter(i => (!i.adminOnly || isAdmin) && (!i.devOnly || IS_DEV))
            if (visibleItems.length === 0) return null
            return (
              <div key={group.label} style={s.menuGroup}>
                <div style={s.groupLabel}>{group.label}</div>
                {visibleItems.map(item => {
                  const active = location.pathname === item.to
                  return (
                    <Link key={item.to} to={item.to} style={{ ...s.menuItem, ...(active ? s.menuItemActive : {}) }}>
                      <span style={s.menuIcon}><MenuIcon name={item.icon} /></span>
                      <span>{item.label}</span>
                      {active && <div style={s.activeBar} />}
                    </Link>
                  )
                })}
              </div>
            )
          })}
        </nav>

        <div style={s.sidebarFooter}>
          <div style={s.userCard}>
            <div style={s.avatar}>{(username || 'U')[0].toUpperCase()}</div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={s.userName}>{username}</div>
              <div style={s.userRole}>{isAdmin ? 'Administrator' : 'User'}</div>
            </div>
          </div>
        </div>
      </aside>

      {/* 메인 영역 */}
      <div style={{ ...s.main, marginLeft: isMobile ? 0 : 220 }}>
        <header style={s.header}>
          {IS_DEV && <div style={s.devBanner}>🛠 개발 테스트 페이지</div>}
          <div style={s.headerLeft}>
            <button onClick={() => isMobile && setMenuOpen(!menuOpen)} style={s.hamburger}>☰</button>
            <span style={s.headerTitle}>{title || 'Dashboard'}</span>
          </div>
          <div style={s.headerRight}>
            {!isMobile && <span style={s.headerDate}>{dateStr} {timeStr}</span>}
            <button onClick={logout} style={s.logoutBtn}>로그아웃</button>
          </div>
        </header>

        <main style={{ ...s.content, padding: isMobile ? 16 : 24 }}>
          {children}
        </main>
      </div>
    </div>
  )
}

const s = {
  wrapper: { display: 'flex', minHeight: '100vh', background: '#f0f2f5' },

  overlay: {
    position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
    background: 'rgba(0,0,0,0.4)', zIndex: 199,
  },

  sidebar: {
    width: 220, minWidth: 220, background: '#1e2235', display: 'flex', flexDirection: 'column',
    color: '#c0c4d6', position: 'fixed', top: 0, left: 0, bottom: 0, zIndex: 200,
  },
  logo: {
    display: 'flex', alignItems: 'center', gap: 7, padding: '18px 12px 14px',
    borderBottom: '1px solid rgba(255,255,255,0.06)', overflow: 'hidden',
  },
  logoDivider: { width: 1, height: 22, background: 'rgba(255,255,255,0.2)', flexShrink: 0 },

  nav: { flex: 1, overflowY: 'auto', padding: '12px 0' },
  menuGroup: { marginBottom: 8 },
  groupLabel: {
    fontSize: 10, fontWeight: 600, color: '#5a5f7a', letterSpacing: 1.5,
    textTransform: 'uppercase', padding: '12px 20px 6px',
  },
  menuItem: {
    display: 'flex', alignItems: 'center', gap: 10, padding: '10px 20px',
    color: '#9a9fb8', textDecoration: 'none', fontSize: 13, fontWeight: 500,
    position: 'relative', transition: 'all 0.15s',
  },
  menuItemActive: { color: '#fff', background: 'rgba(91,106,191,0.15)' },
  menuIcon: { width: 20, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 },
  activeBar: {
    position: 'absolute', left: 0, top: 0, bottom: 0, width: 3,
    background: '#5b6abf', borderRadius: '0 2px 2px 0',
  },

  sidebarFooter: { padding: '16px', borderTop: '1px solid rgba(255,255,255,0.06)' },
  userCard: { display: 'flex', alignItems: 'center', gap: 10 },
  avatar: {
    width: 32, height: 32, borderRadius: '50%', background: '#5b6abf',
    color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontSize: 14, fontWeight: 600,
  },
  userName: { fontSize: 12, color: '#ddd', fontWeight: 500 },
  userRole: { fontSize: 10, color: '#777' },

  main: { flex: 1, marginLeft: 220, display: 'flex', flexDirection: 'column' },

  header: {
    height: 52, background: '#fff', borderBottom: '1px solid #e8e8ec',
    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    padding: '0 16px', position: 'sticky', top: 0, zIndex: 100,
  },
  headerLeft: { display: 'flex', alignItems: 'center', gap: 8 },
  hamburger: {
    background: 'none', border: 'none', fontSize: 18, color: '#888',
    cursor: 'pointer', padding: '4px 6px', lineHeight: 1,
  },
  headerTitle: { fontSize: 15, fontWeight: 600, color: '#333' },
  headerRight: { display: 'flex', alignItems: 'center', gap: 16 },
  headerDate: { fontSize: 12, color: '#999' },
  logoutBtn: {
    padding: '6px 14px', background: '#f0f0f4', color: '#555', border: '1px solid #ddd',
    borderRadius: 4, fontSize: 12, cursor: 'pointer', fontWeight: 500,
  },

  devBanner: {
    position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)',
    background: '#f59e0b', color: '#fff', fontSize: 11, fontWeight: 600,
    padding: '2px 12px', borderRadius: '0 0 4px 4px', letterSpacing: 0.5,
  },

  content: { flex: 1, padding: 24, overflowY: 'auto' },
}
