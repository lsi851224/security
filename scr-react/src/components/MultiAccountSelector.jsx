import { useState, useRef, useEffect } from 'react'

export default function MultiAccountSelector({ accounts, selected = [], onChange, disabled, max = 30 }) {
  const [open, setOpen] = useState(false)
  const [search, setSearch] = useState('')
  const ref = useRef(null)

  const filtered = accounts.filter(a => {
    const t = search.toLowerCase()
    return !t || a.id.includes(t) || a.name.toLowerCase().includes(t) || (a.email || '').toLowerCase().includes(t)
  })

  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const toggle = (id) => {
    if (selected.includes(id)) {
      onChange(selected.filter(s => s !== id))
    } else if (selected.length < max) {
      onChange([...selected, id])
    }
  }

  const selectAll = () => {
    const ids = filtered.map(a => a.id).slice(0, max)
    onChange([...new Set([...selected, ...ids])].slice(0, max))
  }

  const clearAll = () => onChange([])

  return (
    <div ref={ref} style={{ position: 'relative' }}>
      {/* 선택된 계정 태그 */}
      <div
        onClick={() => !disabled && setOpen(true)}
        style={{ ...s.box, ...(disabled ? { opacity: 0.6, pointerEvents: 'none' } : {}) }}
      >
        {selected.length === 0 ? (
          <span style={{ color: '#999', fontSize: 13 }}>계정을 선택하세요 (최대 {max}개)</span>
        ) : (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
            {selected.map(id => {
              const acc = accounts.find(a => a.id === id)
              return (
                <span key={id} style={s.tag}>
                  {acc?.name || id}
                  <button type="button" onClick={(e) => { e.stopPropagation(); toggle(id) }} style={s.tagClose}>×</button>
                </span>
              )
            })}
          </div>
        )}
        <span style={s.arrow}>▼</span>
      </div>

      {/* 드롭다운 */}
      {open && (
        <div style={s.dropdown}>
          <div style={s.searchRow}>
            <input
              type="text"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="🔍 계정 ID, 이름, 이메일 검색..."
              style={s.searchInput}
              autoFocus
            />
          </div>
          <div style={s.actions}>
            <button type="button" onClick={selectAll} style={s.actionBtn}>전체 선택</button>
            <button type="button" onClick={clearAll} style={s.actionBtn}>선택 해제</button>
            <span style={{ fontSize: 11, color: '#999' }}>{selected.length}/{max}개 선택</span>
          </div>
          <div style={s.list}>
            {filtered.length === 0 ? (
              <div style={{ padding: 16, textAlign: 'center', color: '#999', fontSize: 13 }}>검색 결과가 없습니다.</div>
            ) : filtered.map(a => {
              const checked = selected.includes(a.id)
              const atMax = selected.length >= max && !checked
              return (
                <div
                  key={a.id}
                  onClick={() => !atMax && toggle(a.id)}
                  style={{ ...s.item, ...(checked ? s.itemChecked : {}), ...(atMax ? { opacity: 0.4, cursor: 'not-allowed' } : {}) }}
                >
                  <input type="checkbox" checked={checked} readOnly style={{ marginRight: 10, accentColor: '#5b6abf' }} />
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: 13, fontWeight: checked ? 600 : 400 }}>
                      {a.name} <span style={{ color: '#999', fontWeight: 400 }}>({a.id})</span>
                    </div>
                    <div style={{ fontSize: 11, color: '#888' }}>{a.email || '-'}</div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

const s = {
  box: {
    minHeight: 42, padding: '6px 32px 6px 10px', border: '1px solid #ddd', borderRadius: 4,
    background: '#fff', cursor: 'pointer', position: 'relative', display: 'flex', alignItems: 'center',
  },
  arrow: { position: 'absolute', right: 10, top: '50%', transform: 'translateY(-50%)', fontSize: 12, color: '#666' },
  tag: {
    display: 'inline-flex', alignItems: 'center', gap: 4, padding: '2px 8px',
    background: '#eef0fb', color: '#5b6abf', borderRadius: 12, fontSize: 12, fontWeight: 500,
  },
  tagClose: {
    background: 'none', border: 'none', color: '#5b6abf', cursor: 'pointer',
    fontSize: 14, fontWeight: 700, padding: 0, lineHeight: 1,
  },
  dropdown: {
    position: 'absolute', top: '100%', left: 0, right: 0, background: '#fff',
    border: '1px solid #ddd', borderTop: 'none', borderRadius: '0 0 6px 6px',
    zIndex: 1000, boxShadow: '0 4px 12px rgba(0,0,0,0.12)',
  },
  searchRow: { padding: '8px 10px', borderBottom: '1px solid #f0f0f0' },
  searchInput: { width: '100%', padding: '8px 10px', border: '1px solid #eee', borderRadius: 4, fontSize: 13, outline: 'none' },
  actions: { display: 'flex', alignItems: 'center', gap: 8, padding: '6px 10px', borderBottom: '1px solid #f0f0f0' },
  actionBtn: {
    background: 'none', border: '1px solid #ddd', borderRadius: 4, padding: '3px 10px',
    fontSize: 11, color: '#555', cursor: 'pointer',
  },
  list: { maxHeight: 240, overflowY: 'auto' },
  item: { display: 'flex', alignItems: 'center', padding: '8px 10px', cursor: 'pointer', borderBottom: '1px solid #f8f8f8' },
  itemChecked: { background: '#f5f6ff' },
}
