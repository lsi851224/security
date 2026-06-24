export default function ProgressBar({ percent = 0, text = '' }) {
  return (
    <div style={{ margin: '20px 0' }}>
      <div style={styles.bar}>
        <div
          style={{
            ...styles.fill,
            width: `${percent}%`,
            ...(percent > 0 && percent < 100 ? { animation: 'progressPulse 2s ease-in-out infinite' } : {}),
          }}
        />
      </div>
      <div style={styles.text}>{percent}%</div>
      {text && <div style={styles.step}>{text}</div>}
    </div>
  )
}

const styles = {
  bar: {
    width: '100%', height: 20, background: '#e9ecef',
    borderRadius: 10, overflow: 'hidden', position: 'relative',
  },
  fill: {
    height: '100%',
    background: 'linear-gradient(90deg, #3498db 0%, #2ecc71 100%)',
    transition: 'width 0.5s ease',
    borderRadius: 10,
  },
  text: { textAlign: 'center', marginTop: 5, fontWeight: 500, color: '#2c3e50' },
  step: { textAlign: 'center', marginTop: 3, fontSize: 13, color: '#7f8c8d' },
}
