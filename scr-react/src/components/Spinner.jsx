export default function Spinner({ size = 28, color = '#5b6abf', label = '로딩 중' }) {
  const inline = !label
  return (
    <div style={{ display: inline ? 'inline-flex' : 'flex', flexDirection: inline ? 'row' : 'column', alignItems: 'center', justifyContent: 'center', gap: inline ? 0 : 10, padding: inline ? 0 : 20 }}>
      <svg width={size} height={size} viewBox="0 0 24 24" style={{ animation: 'spin 0.8s linear infinite', verticalAlign: 'middle' }}>
        <circle cx="12" cy="12" r="10" fill="none" stroke={inline ? 'rgba(255,255,255,0.3)' : '#e8e8ec'} strokeWidth="3" />
        <path d="M12 2a10 10 0 0 1 10 10" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" />
      </svg>
      {label && <span style={{ fontSize: 12, color: '#999' }}>{label}</span>}
      <style>{`@keyframes spin { to { transform: rotate(360deg) } }`}</style>
    </div>
  )
}
