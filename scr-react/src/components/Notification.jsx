import { useState, useEffect } from 'react'

const bgMap = { error: '#e74c3c', success: '#27ae60', info: '#3498db', warning: '#f39c12' }

export default function Notification({ message, type = 'info', onClose }) {
  useEffect(() => {
    const timer = setTimeout(onClose, 3000)
    return () => clearTimeout(timer)
  }, [onClose])

  return (
    <div
      style={{
        position: 'fixed',
        top: 20,
        right: 20,
        padding: '15px 20px',
        borderRadius: 8,
        color: 'white',
        fontWeight: 500,
        zIndex: 9999,
        maxWidth: 350,
        background: bgMap[type] || bgMap.info,
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        animation: 'fadeIn 0.3s ease',
        fontSize: 14,
      }}
    >
      {message}
    </div>
  )
}
