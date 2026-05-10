import { LineChart, Line, ResponsiveContainer, Tooltip } from 'recharts'

export default function FXCard({ pair, currency, fxData, historyData }) {
  if (fxData.loading) return <div className="card loading">Loading {pair}…</div>
  if (fxData.error)   return <div className="card error">Error: {fxData.error}</div>

  const rate = fxData.data?.rates?.[currency]
  if (!rate) return <div className="card error">No data for {pair}</div>

  const sparkData = historyData?.data?.rates
    ? Object.entries(historyData.data.rates).map(([d, vals]) => ({
        date: d,
        rate: vals[currency] ?? vals[Object.keys(vals)[0]],
      }))
    : []

  const avg =
    sparkData.length > 0
      ? sparkData.reduce((s, d) => s + d.rate, 0) / sparkData.length
      : null

  const badge =
    avg != null
      ? rate > avg * 1.005
        ? { label: 'Above Avg', cls: 'badge-up' }
        : rate < avg * 0.995
        ? { label: 'Below Avg', cls: 'badge-down' }
        : { label: 'Near Avg', cls: 'badge-neutral' }
      : null

  return (
    <div className="card fx-card">
      <div className="card-header">
        <span className="card-title">{pair}</span>
        {badge && <span className={`badge ${badge.cls}`}>{badge.label}</span>}
      </div>
      <div className="card-rate">{rate.toFixed(4)}</div>
      {sparkData.length > 0 && (
        <ResponsiveContainer width="100%" height={60}>
          <LineChart data={sparkData}>
            <Line type="monotone" dataKey="rate" dot={false} stroke="#4f8ef7" strokeWidth={1.5} />
            <Tooltip formatter={v => v.toFixed(4)} labelFormatter={() => ''} />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}
