import { useEffect, useState } from 'react'
import FXCard from './components/FXCard'
import MarketCard from './components/MarketCard'
import RatesCard from './components/RatesCard'
import TransferSignal from './components/TransferSignal'
import { useMarketData } from './hooks/useMarketData'

const REFRESH_INTERVAL = 5 * 60 * 1000

export default function App() {
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const id = setInterval(() => setRefreshKey(k => k + 1), REFRESH_INTERVAL)
    return () => clearInterval(id)
  }, [])

  const fx = useMarketData('/api/fx/rates', refreshKey)
  const fxHistory = useMarketData('/api/fx/history/GBP-USD', refreshKey)
  const markets = useMarketData('/api/markets/indices', refreshKey)
  const rates = useMarketData('/api/rates/interest', refreshKey)
  const signal = useMarketData('/api/signal/transfer', refreshKey)

  return (
    <div className="app">
      <header className="app-header">
        <h1>Financial Pulse</h1>
        <span className="refresh-note">Auto-refreshes every 5 min</span>
      </header>

      <main>
        <section className="section">
          <h2>FX Rates</h2>
          <div className="card-row">
            <FXCard pair="GBP/USD" currency="USD" fxData={fx} historyData={fxHistory} />
            <FXCard pair="GBP/EUR" currency="EUR" fxData={fx} historyData={null} />
          </div>
        </section>

        <section className="section">
          <h2>Equity Indices</h2>
          <div className="card-row">
            <MarketCard label="S&P 500"  indexKey="sp500"   data={markets} />
            <MarketCard label="FTSE 100" indexKey="ftse100" data={markets} />
            <MarketCard label="DAX"      indexKey="dax"     data={markets} />
          </div>
        </section>

        <section className="section">
          <h2>Interest Rates</h2>
          <RatesCard data={rates} />
        </section>

        <section className="section">
          <h2>Transfer Signal</h2>
          <TransferSignal data={signal} />
        </section>
      </main>
    </div>
  )
}
