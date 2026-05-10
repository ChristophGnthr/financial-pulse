const ROWS = [
  { label: '30yr Mortgage', key: 'mortgage_30yr' },
  { label: '10yr Treasury', key: 'treasury_10yr' },
  { label: '10yr UK Gilt',  key: 'uk_gilt_10yr'  },
]

export default function RatesCard({ data }) {
  if (data.loading) return <div className="card loading">Loading rates…</div>
  if (data.error)   return <div className="card error">Error: {data.error}</div>
  if (!data.data)   return null

  return (
    <div className="card rates-card">
      {ROWS.map(({ label, key }) => {
        const entry = data.data[key]
        return (
          <div key={key} className="rate-row">
            <span className="rate-label">{label}</span>
            <span className="rate-value">
              {entry?.rate != null ? `${entry.rate.toFixed(2)}%` : 'N/A'}
            </span>
          </div>
        )
      })}
    </div>
  )
}
