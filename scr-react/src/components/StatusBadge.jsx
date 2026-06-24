const colorMap = {
  queued: { bg: '#ede9fe', color: '#5b21b6' },
  pending: { bg: '#fff3cd', color: '#856404' },
  starting: { bg: '#fff3cd', color: '#856404' },
  running: { bg: '#d1ecf1', color: '#0c5460' },
  scanning: { bg: '#d1ecf1', color: '#0c5460' },
  completed: { bg: '#d4edda', color: '#155724' },
  failed: { bg: '#f8d7da', color: '#721c24' },
  terminated: { bg: '#e2e3e5', color: '#383d41' },
  confirmed: { bg: '#d4edda', color: '#155724' },
  disabled: { bg: '#f8d7da', color: '#721c24' },
  enabled: { bg: '#d4edda', color: '#155724' },
}

export default function StatusBadge({ status }) {
  const key = (status || '').toLowerCase()
  const colors = colorMap[key] || { bg: '#e9ecef', color: '#495057' }

  return (
    <span
      style={{
        display: 'inline-block',
        padding: '4px 10px',
        borderRadius: 12,
        fontSize: 12,
        fontWeight: 500,
        background: colors.bg,
        color: colors.color,
        textTransform: 'uppercase',
      }}
    >
      {status}
    </span>
  )
}
