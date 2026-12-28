import { useState } from 'react'
import { AlertTriangle, ArrowDownRight, ArrowRight, ArrowUpRight, Gauge, Minus } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { Async, Badge, Card, PageHeader, StatCard } from '../components/ui'
import { AgentCard, EVAL_NOTE, ForecastChart, InsufficientHistory, ModelTable, TREND_TONE } from '../components/ForecastParts'

const ICON = { Increasing: ArrowUpRight, Stable: Minus, Decreasing: ArrowDownRight }

export default function JobDemandForecast() {
  const all = useAsync(api.roleForecasts, [])
  const [role, setRole] = useState('AI Engineer')
  const one = useAsync(() => api.roleForecast(role), [role])

  return (
    <>
      <PageHeader title="Future Job Demand Prediction" subtitle="Module 5 - The Forecasting Agent counts the openings for each job role over time, trains forecasting models, and predicts the next 12 months." />
      <Async state={all} loadingText="The Forecasting Agent is working...">{(d) => {
        if (d.insufficient) return <InsufficientHistory months={d.history_months} log={d.log} />
        const avgMae = d.roles.reduce((a, r) => a + r.mae, 0) / d.roles.length
        return (
          <>
            <div className="banner"><AlertTriangle size={18} /><span>{d.disclaimer}</span></div>
            <div className="grid grid-4 mt-sm">
              <StatCard icon={ArrowUpRight} tone="mint" label="Roles with increasing demand" value={d.summary.Increasing} />
              <StatCard icon={Minus} tone="blue" label="Roles with stable demand" value={d.summary.Stable} />
              <StatCard icon={ArrowDownRight} tone="pink" label="Roles with decreasing demand" value={d.summary.Decreasing} />
              <StatCard icon={Gauge} tone="purple" label="Average error (MAE)" value={avgMae.toFixed(1)} hint="postings per month" />
            </div>

            <Card className="mt" title="Predicted demand for every job role" subtitle="Click a row to see its forecast chart. Next 12 months vs the last 12 months.">
              <div className="table-wrap"><table>
                <thead><tr><th>Job role</th><th>Openings (last 12 mo)</th><th>Predicted (next 12 mo)</th><th>Change</th><th>Outlook</th><th>Model</th><th>MAE</th><th>RMSE</th></tr></thead>
                <tbody>{d.roles.map((r) => {
                  const I = ICON[r.trend]
                  return (
                    <tr key={r.name} onClick={() => setRole(r.name)} style={{ cursor: 'pointer', background: r.name === role ? 'var(--lavender)' : undefined }}>
                      <td><strong>{r.name}</strong></td><td>{r.last_12m.toLocaleString()}</td><td><ArrowRight size={12} style={{ verticalAlign: -1 }} /> {r.next_12m.toLocaleString()}</td>
                      <td className={r.growth_pct >= 0 ? 'growth-up' : ''} style={r.growth_pct < 0 ? { color: 'var(--on-red)', fontWeight: 700 } : undefined}>{r.growth_pct > 0 ? '+' : ''}{r.growth_pct}%</td>
                      <td><Badge tone={TREND_TONE[r.trend]}><I size={11} style={{ verticalAlign: -1 }} /> {r.trend}</Badge></td>
                      <td className="small">{r.best_model}</td><td>{r.mae.toFixed(2)}</td><td>{r.rmse.toFixed(2)}</td>
                    </tr>
                  )
                })}</tbody>
              </table></div>
            </Card>

            <Card className="mt" title={`${role}: actual history vs predicted demand`} subtitle="Green = real monthly openings, orange = how the model did on the last 6 months it had not seen, purple = prediction"
              action={<select value={role} onChange={(e) => setRole(e.target.value)} style={{ width: 230 }} aria-label="Role to forecast">{d.roles.map((r) => <option key={r.name}>{r.name}</option>)}</select>}>
              <Async state={one}>{(f) => (
                <>
                  <ForecastChart f={f} unit="openings / month" />
                  <div className="mt-sm"><ModelTable f={f} /></div>
                  <p className="tiny muted mt-sm">{EVAL_NOTE}</p>
                </>
              )}</Async>
            </Card>
            <div className="mt"><AgentCard log={d.log} note="Results are sent to the Skill Gap Agent and the Recommendation Agent" /></div>
          </>
        )
      }}</Async>
    </>
  )
}
