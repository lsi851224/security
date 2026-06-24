import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import MultiAccountSelector from '../components/MultiAccountSelector'
import { loadAccounts } from '../services/api'

export default function MultiSelectDemo() {
  const [accounts, setAccounts] = useState([])
  const [selected, setSelected] = useState([])

  useEffect(() => {
    loadAccounts().then(a => setAccounts(a || [])).catch(() => {})
  }, [])

  return (
    <Layout title="멀티 계정 선택 샘플">
      <div style={{ maxWidth: 700, margin: '0 auto' }}>
        <div style={{ background: '#fff', border: '1px solid #e8e8ec', borderRadius: 8, padding: 24 }}>
          <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 16 }}>대상 계정 선택 (최대 10개)</h3>
          <MultiAccountSelector
            accounts={accounts}
            selected={selected}
            onChange={setSelected}
            max={10}
          />
          {selected.length > 0 && (
            <div style={{ marginTop: 20, padding: 16, background: '#f8f9fa', borderRadius: 6, fontSize: 13 }}>
              <strong>선택된 계정 ({selected.length}개):</strong>
              <ul style={{ margin: '8px 0 0', paddingLeft: 20 }}>
                {selected.map(id => {
                  const acc = accounts.find(a => a.id === id)
                  return <li key={id}>{acc?.name || id} ({id})</li>
                })}
              </ul>
            </div>
          )}
          <button
            disabled={selected.length === 0}
            style={{
              marginTop: 16, padding: '10px 24px', background: selected.length > 0 ? '#5b6abf' : '#ccc',
              color: '#fff', border: 'none', borderRadius: 6, fontSize: 14, fontWeight: 600, cursor: selected.length > 0 ? 'pointer' : 'not-allowed',
            }}
          >
            {selected.length > 0 ? `${selected.length}개 계정 점검 시작` : '계정을 선택하세요'}
          </button>
        </div>
      </div>
    </Layout>
  )
}
