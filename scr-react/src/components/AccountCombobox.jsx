import { useState, useRef, useEffect } from 'react'

export default function AccountCombobox({ accounts, value, onChange, disabled }) {
  const [open, setOpen] = useState(false)
  const [search, setSearch] = useState('')
  const [highlightIdx, setHighlightIdx] = useState(-1)
  const ref = useRef(null)

  const filtered = accounts.filter(a => {
    const t = search.toLowerCase()
    return !t || a.id.includes(t) || a.name.toLowerCase().includes(t) || a.email.toLowerCase().includes(t)
  })

  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const select = (account) => {
    setSearch(`${account.name} (${account.id})`)
    onChange(account.id)
    setOpen(false)
  }

  const handleKeyDown = (e) => {
    if (!open) return
    if (e.key === 'ArrowDown') { e.preventDefault(); setHighlightIdx(i => Math.min(i + 1, filtered.length - 1)) }
    if (e.key === 'ArrowUp') { e.preventDefault(); setHighlightIdx(i => Math.max(i - 1, 0)) }
    if (e.key === 'Enter' && highlightIdx >= 0) { e.preventDefault(); select(filtered[highlightIdx]) }
    if (e.key === 'Escape') setOpen(false)
  }

  return (
    <div ref={ref} style={{ position: 'relative' }}>
      <div style={{ display: 'flex' }}>
        <input
          type="text"
          value={search}
          onChange={e => { setSearch(e.target.value); setOpen(true); setHighlightIdx(-1) }}
          onFocus={() => setOpen(true)}
          onKeyDown={handleKeyDown}
          placeholder="계정 ID, 이름 또는 이메일로 검색..."
          disabled={disabled}
          style={styles.input}
        />
        <button type="button" onClick={() => setOpen(!open)} style={styles.toggle} disabled={disabled}>▼</button>
      </div>
      {open && (
        <div style={styles.dropdown}>
          {filtered.length === 0 ? (
            <div style={styles.noResult}>검색 결과가 없습니다.</div>
          ) : filtered.map((a, i) => (
            <div
              key={a.id}
              onClick={() => select(a)}
              style={{ ...styles.item, ...(i === highlightIdx ? styles.itemHighlight : {}) }}
            >
              <strong>{a.name}</strong> ({a.id})<br />
              <small style={{ color: '#888' }}>{a.email}</small>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

const styles = {
  input: {
    flex: 1, padding: '10px 40px 10px 10px', border: '1px solid #ddd',
    borderRadius: 4, fontSize: 14, background: 'white', width: '100%',
  },
  toggle: {
    position: 'absolute', right: 0, top: 0, bottom: 0, width: 30,
    border: 'none', background: 'none', cursor: 'pointer', fontSize: 12, color: '#666',
  },
  dropdown: {
    position: 'absolute', top: '100%', left: 0, right: 0, background: 'white',
    border: '1px solid #ddd', borderTop: 'none', borderRadius: '0 0 4px 4px',
    maxHeight: 200, overflowY: 'auto', zIndex: 1000, boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
  },
  item: { padding: 10, cursor: 'pointer', borderBottom: '1px solid #f0f0f0' },
  itemHighlight: { background: '#007bff', color: 'white' },
  noResult: { padding: 10, textAlign: 'center', color: '#999', fontStyle: 'italic' },
}
