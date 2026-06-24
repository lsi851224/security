import { useRef } from 'react'

export default function Modal({ open, onClose, title, children }) {
  const mouseDownTarget = useRef(null)

  if (!open) return null

  return (
    <div
      style={s.overlay}
      onMouseDown={e => { mouseDownTarget.current = e.target }}
      onClick={e => {
        if (e.target === e.currentTarget && mouseDownTarget.current === e.currentTarget) onClose()
      }}
    >
      <div style={s.content} onClick={e => e.stopPropagation()}>
        <div style={s.header}>
          <h3 style={s.title}>{title}</h3>
          <button style={s.close} onClick={onClose}>✕</button>
        </div>
        <div style={s.body}>{children}</div>
      </div>
    </div>
  )
}

const s = {
  overlay: {
    position: 'fixed', top: 0, left: 0, width: '100%', height: '100%',
    background: 'rgba(0,0,0,0.35)', zIndex: 1000,
    display: 'flex', justifyContent: 'center', alignItems: 'center',
  },
  content: {
    background: '#fff', borderRadius: 8, width: '90%', maxWidth: 600,
    maxHeight: '80vh', overflowY: 'auto',
    boxShadow: '0 8px 30px rgba(0,0,0,0.12)', animation: 'fadeIn 0.2s ease',
  },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '18px 24px', borderBottom: '1px solid #e8e8ec',
  },
  title: { fontSize: 15, fontWeight: 600, color: '#333', margin: 0 },
  close: {
    background: 'none', border: 'none', color: '#999',
    fontSize: 18, cursor: 'pointer', padding: '0 2px', lineHeight: 1,
  },
  body: { padding: 24 },
}
