export default function MarketCard({ label, indexKey, data }) {
  if (data.loading) return <div className="card loading">Loading {label}…</div>
  if (data.error)   return <div className="card error">Error: {data.error}</div>

  const index = data.data?.[indexKey]
  if (!index)        return <div className="card error">No data for {label}</div>
  if (index.unavailable) return <div className="card loading">{label}: unavailable</div>
  if (index.error)       return <div className="card error">{label}: {index.error}</div>

  const up = index.change_pct >= 0

  return (
    <div className="card market-card">
      <div className="card-title">{label}</div>
      <div className="card-rate">{index.price.toLocaleString(undefined, { maximumFractionDigits: 2 })}</div>
      <div className={`card-change ${up ? 'change-up' : 'change-down'}`}>
        {up ? '+' : ''}{index.change_pct}%
      </div>
    </div>
  )
}
