import { useState, useRef, useEffect } from 'react'

export default function ActionDropdown({ items }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  return (
    <div ref={ref} style={{ position: 'relative', display: 'inline-block' }}>
      <button onClick={() => setOpen(!open)} style={s.trigger}>⋮</button>
      {open && (
        <div style={s.menu}>
          {items.map((item, i) => (
            <a
              key={i}
              onClick={() => { setOpen(false); item.onClick() }}
              style={{ ...s.menuItem, ...(item.danger ? s.danger : {}) }}
            >
              {item.label}
            </a>
          ))}
        </div>
      )}
    </div>
  )
}

const s = {
  trigger: {
    background: '#f0f0f0', border: 'none', padding: '6px 10px', borderRadius: 6,
    cursor: 'pointer', fontSize: 16, fontWeight: 'bold', lineHeight: 1, color: '#555',
  },
  menu: {
    position: 'absolute', right: 0, top: '100%', marginTop: 4,
    background: '#fff', border: '1px solid #ddd', borderRadius: 8,
    boxShadow: '0 4px 12px rgba(0,0,0,0.15)', minWidth: 180, zIndex: 1000,
    overflow: 'hidden',
  },
  menuItem: {
    display: 'block', padding: '10px 14px', color: '#333', textDecoration: 'none',
    cursor: 'pointer', fontSize: 13, borderBottom: '1px solid #f0f0f0',
    transition: 'background 0.15s',
  },
  danger: { color: '#dc3545' },
}
