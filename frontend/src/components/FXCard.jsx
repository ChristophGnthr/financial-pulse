import { useMarketData } from '../hooks/useMarketData'
import {
  LineChart,
  Line,
  ReferenceLine,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

const HISTORY_SLUGS = {
  'GBP/USD': 'GBP-USD',
  'EUR/USD': 'EUR-USD',
  'USD/JPY': 'USD-JPY',
}

function Sparkline({ pair, currentRate }) {
  const slug = HISTORY_SLUGS[pair]
  const { data } = useMarketData(`/api/fx/history/${slug}`)

  if (!data?.history || data.history.length === 0) {
    return <div style={{ height: 64 }} />
  }

  const rates = data.history.map(d => d.rate)
  const avg = rates.reduce((a, b) => a + b, 0) / rates.length
  const min = Math.min(...rates)
  const max = Math.max(...rates)
  const buffer = (max - min) * 0.2 || 0.001
  const domain = [min - buffer, max + buffer]
  const decimals = pair === 'USD/JPY' ? 2 : 4
  const pctFromAvg = ((currentRate - avg) / avg) * 100

  return (
    <div>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        fontSize: '0.72rem',
        color: '#94a3b8',
        marginBottom: '0.2rem',
        marginTop: '0.5rem',
      }}>
        <span>90d avg: {avg.toFixed(decimals)}</span>
        <span style={{ color: pctFromAvg >= 0 ? '#16a34a' : '#dc2626', fontWeight: 500 }}>
          {pctFromAvg >= 0 ? '+' : ''}{pctFromAvg.toFixed(2)}% vs avg
        </span>
      </div>
      <ResponsiveContainer width="100%" height={64}>
        <LineChart data={data.history} margin={{ top: 4, right: 4, left: 0, bottom: 4 }}>
          <YAxis domain={domain} hide />
          <ReferenceLine
            y={avg}
            stroke="#94a3b8"
            strokeDasharray="3 3"
            strokeWidth={1}
          />
          <Line
            type="monotone"
            dataKey="rate"
            stroke="#6366f1"
            dot={false}
            strokeWidth={1.5}
          />
          <Tooltip
            formatter={(v) => [v.toFixed(decimals), pair]}
            labelFormatter={(l) => l}
            contentStyle={{ fontSize: 11 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

function PairCard({ pair, rate, date }) {
  const decimals = pair === 'USD/JPY' ? 2 : 4
  return (
    <div className="card" style={{ minWidth: 200 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <span className="card-title">{pair}</span>
        <span className="card-subtitle">{date}</span>
      </div>
      <div style={{ fontSize: '1.6rem', fontWeight: 700, fontVariantNumeric: 'tabular-nums', margin: '0.25rem 0' }}>
        {rate?.toFixed(decimals)}
      </div>
      <Sparkline pair={pair} currentRate={rate} />
    </div>
  )
}

export default function FXCard() {
  const { data, loading, error } = useMarketData('/api/fx/rates', 300_000)

  if (loading) return <div className="card"><p className="muted">Loading FX rates…</p></div>
  if (error)   return <div className="card"><p className="error">Error: {error}</p></div>

  return (
    <>
      {data.map(({ pair, rate, date }) => (
        <PairCard key={pair} pair={pair} rate={rate} date={date} />
      ))}
    </>
  )
}