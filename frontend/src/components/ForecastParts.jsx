import { useMemo } from 'react'
import { Link } from 'react-router-dom'
import { Bot, CalendarRange, CheckCircle2 } from 'lucide-react'
import { useApp } from '../context/AppContext'
import { Area, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Badge, Card, ChartTooltipStyle } from './ui'

export const TREND_TONE = { Increasing: 'mint', Stable: 'gray', Decreasing: 'red' }
export const LABEL_TONE = { 'High Demand': 'purple', Emerging: 'mint', Stable: 'gray', Declining: 'red' }

// Shows what the Forecasting Agent did, step by step (taken from the backend log).
export function AgentCard({ name = 'Forecasting Agent', log, note }) {
  return (
    <Card title={<span><Bot size={17} style={{ verticalAlign: -3 }} /> {name}</span>} subtitle={note || 'The agent runs these steps whenever the dataset changes'}>
      <ol className="step-list">{log.map((l, i) => (
        <li key={l.step}><span className="n"><CheckCircle2 size={16} /></span><div><strong className="small">{i + 1}. {l.step}</strong><p className="tiny muted">{l.detail}</p></div><span /></li>
      ))}</ol>
    </Card>
  )
}

// History + back-test + forecast with an 80% interval, for one series (a role or a skill).
export function ForecastChart({ f, unit }) {
  const data = useMemo(() => {
    const rows = f.history.months.map((m, i) => ({ month: m, actual: f.history.demand[i] }))
    f.backtest.months.forEach((m, i) => { rows.find((r) => r.month === m).backtest = f.backtest.predicted[i] })
    rows[rows.length - 1].forecast = rows[rows.length - 1].actual
    return [...rows, ...f.forecast.map((p) => ({ month: p.month, forecast: p.value, band: [p.lo, p.hi] }))]
  }, [f])
  return (
    <div className="chart-box"><ResponsiveContainer>
      <ComposedChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
        <XAxis dataKey="month" tick={{ fontSize: 11 }} interval={5} /><YAxis tick={{ fontSize: 11 }} allowDecimals={false} label={{ value: unit, angle: -90, position: 'insideLeft', fontSize: 11, fill: 'var(--muted)' }} />
        <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 12 }} />
        <Area dataKey="band" name="80% interval" stroke="none" fill="#a29bfe" fillOpacity={0.22} />
        <Line dataKey="actual" name="Actual (history)" stroke="#38d9a9" strokeWidth={2.5} dot={false} />
        <Line dataKey="backtest" name="Model on last 6 months" stroke="#f59f00" strokeWidth={2.5} dot={false} strokeDasharray="4 3" />
        <Line dataKey="forecast" name="Predicted future" stroke="#6c5ce7" strokeWidth={2.5} dot={false} strokeDasharray="6 4" />
      </ComposedChart>
    </ResponsiveContainer></div>
  )
}

export function ModelTable({ f }) {
  return (
    <div className="table-wrap"><table>
      <thead><tr><th>Candidate model</th><th>MAE</th><th>RMSE</th><th>MAPE %</th><th></th></tr></thead>
      <tbody>{f.candidates.map((c) => (
        <tr key={c.model}><td><strong>{c.model}</strong></td><td>{c.mae.toFixed(2)}</td><td>{c.rmse.toFixed(2)}</td><td>{c.mape.toFixed(1)}</td>
          <td>{c.model === f.best_model && <Badge tone="mint">Selected (lowest RMSE)</Badge>}</td></tr>
      ))}</tbody>
    </table></div>
  )
}

export const EVAL_NOTE = 'MAE = average error in postings per month; RMSE = like MAE but punishes big misses. Both come from a rolling back-test: the model is trained on the past and asked to predict the next 6 months, three times.'

// Shown instead of the forecast when the dataset covers fewer than 12 months of posting dates.
export function InsufficientHistory({ months, log }) {
  const { sessionRole } = useApp()
  return (
    <>
      <Card>
        <div className="state-box">
          <CalendarRange size={30} />
          <p><strong>Not enough history to forecast</strong></p>
          <p className="muted small" style={{ maxWidth: 560 }}>The loaded dataset covers only {months} month{months === 1 ? '' : 's'} of posting dates, and forecasting needs at least 12.
            Trend analysis, skill gaps, recommendations and the roadmap still work. To enable predictions, the dataset must span a longer period (or combine several monthly files into one).</p>
          {sessionRole === 'admin'
            ? <Link to="/data" className="btn btn-primary">Go to Job Data Collection</Link>
            : <p className="tiny muted">Ask an administrator to update the dataset to enable predictions.</p>}
        </div>
      </Card>
      <div className="mt"><AgentCard log={log} /></div>
    </>
  )
}
