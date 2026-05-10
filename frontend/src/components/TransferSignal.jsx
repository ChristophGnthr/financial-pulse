export default function TransferSignal({ data }) {
  if (data.loading) return <div className="card loading">Calculating signal…</div>
  if (data.error)   return <div className="card error">Error: {data.error}</div>
  if (!data.data)   return null

  const { signal, message, today_rate, avg_90d, threshold_pct } = data.data

  const cls =
    signal === 'above' ? 'signal-above' :
    signal === 'below' ? 'signal-below' :
    'signal-neutral'

  return (
    <div className={`card signal-card ${cls}`}>
      <div className="signal-message">{message}</div>
      <div className="signal-details">
        <span>Today: {today_rate?.toFixed(4)}</span>
        <span>90d avg: {avg_90d?.toFixed(4)}</span>
        <span>Threshold: ±{threshold_pct}%</span>
      </div>
    </div>
  )
}
