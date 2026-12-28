import { useMemo, useState } from 'react'
import { AlertTriangle, Flame, Minus, Rocket, TrendingDown } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { Async, Badge, Card, ChartTooltipStyle, PageHeader, StatCard } from '../components/ui'
import { AgentCard, EVAL_NOTE, ForecastChart, InsufficientHistory, LABEL_TONE, ModelTable } from '../components/ForecastParts'

const CATS = ['High Demand', 'Emerging', 'Stable', 'Declining']
const CAT_ICON = { 'High Demand': Flame, Emerging: Rocket, Stable: Minus, Declining: TrendingDown }
const CAT_TONE = { 'High Demand': 'purple', Emerging: 'mint', Stable: 'blue', Declining: 'pink' }
const CAT_HELP = { 'High Demand': 'Mentioned in a large share of postings', Emerging: 'Fast-growing (+20% or more)', Stable: 'Steady demand', Declining: 'Expected to shrink (-5% or less)' }

export default function SkillDemandForecast() {
  const all = useAsync(api.skillForecasts, [])
  const [cat, setCat] = useState('All')
  const [skill, setSkill] = useState('Docker')
  const one = useAsync(() => api.skillForecast(skill), [skill])
  const rows = useMemo(() => (all.data?.skills || []).filter((s) => cat === 'All' || s.label === cat), [all.data, cat])

  return (
    <>
      <PageHeader title="Future Skill Demand Prediction" subtitle="Module 6 - The Forecasting Agent tracks how often each skill appears in job postings over time, predicts future demand, and ranks the skills." />
      <Async state={all} loadingText="The Forecasting Agent is working...">{(d) => {
        if (d.insufficient) return <InsufficientHistory months={d.history_months} log={d.log} />
        const top = d.skills.slice(0, 14).map((s) => ({ skill: s.name, Current: s.last_12m, Predicted: s.next_12m }))
        return (
          <>
            <div className="banner"><AlertTriangle size={18} /><span>{d.disclaimer}</span></div>
            <div className="grid grid-4 mt-sm">
              {CATS.map((c) => {
                const I = CAT_ICON[c]
                return (
                  <button key={c} className="card hover stat-card" style={{ textAlign: 'left', cursor: 'pointer', outline: cat === c ? '2px solid var(--purple)' : 'none' }} onClick={() => setCat(cat === c ? 'All' : c)} aria-pressed={cat === c}>
                    <div className={`icon-box tone-${CAT_TONE[c]}`}><I size={22} /></div>
                    <div><p className="muted small">{c}</p><p className="stat-value">{d.summary[c]}</p><p className="muted tiny">{CAT_HELP[c]}</p></div>
                  </button>
                )
              })}
            </div>

            <Card className="mt" title="Current vs predicted skill demand" subtitle="Postings mentioning the skill: last 12 months compared with the predicted next 12 months (top 14 skills)">
              <div className="chart-box"><ResponsiveContainer>
                <BarChart data={top}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" vertical={false} /><XAxis dataKey="skill" tick={{ fontSize: 10 }} interval={0} angle={-30} textAnchor="end" height={70} /><YAxis tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 12 }} />
                  <Bar dataKey="Current" fill="#a29bfe" radius={[6, 6, 0, 0]} /><Bar dataKey="Predicted" fill="#38d9a9" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer></div>
            </Card>

            <Card className="mt" title="Skills ranked by predicted future demand" subtitle="Click a skill to see its forecast. Click a category above to filter."
              action={<div className="tabs">{['All', ...CATS].map((c) => <button key={c} className={`tab ${cat === c ? 'on' : ''}`} onClick={() => setCat(c)}>{c}</button>)}</div>}>
              <div className="table-wrap" style={{ maxHeight: 460, overflowY: 'auto' }}><table>
                <thead><tr><th>Rank</th><th>Skill</th><th>Category</th><th>Share of postings</th><th>Last 12 mo</th><th>Predicted</th><th>Growth</th><th>MAE</th><th>RMSE</th></tr></thead>
                <tbody>{rows.map((s) => (
                  <tr key={s.name} onClick={() => setSkill(s.name)} style={{ cursor: 'pointer', background: s.name === skill ? 'var(--lavender)' : undefined }}>
                    <td>#{s.rank}</td><td><strong>{s.name}</strong></td><td><Badge tone={LABEL_TONE[s.label]}>{s.label}</Badge></td><td>{s.share_pct}%</td>
                    <td>{s.last_12m.toLocaleString()}</td><td>{s.next_12m.toLocaleString()}</td>
                    <td className={s.growth_pct >= 0 ? 'growth-up' : ''} style={s.growth_pct < 0 ? { color: 'var(--on-red)', fontWeight: 700 } : undefined}>{s.growth_pct > 0 ? '+' : ''}{s.growth_pct}%</td>
                    <td>{s.mae.toFixed(2)}</td><td>{s.rmse.toFixed(2)}</td>
                  </tr>
                ))}</tbody>
              </table></div>
            </Card>

            <Card className="mt" title={`${skill}: demand history and forecast`} subtitle="Postings per month that mention the skill"
              action={<select value={skill} onChange={(e) => setSkill(e.target.value)} style={{ width: 220 }} aria-label="Skill to forecast">{d.skills.map((s) => <option key={s.name}>{s.name}</option>)}</select>}>
              <Async state={one}>{(f) => (<><ForecastChart f={f} unit="postings / month" /><div className="mt-sm"><ModelTable f={f} /></div><p className="tiny muted mt-sm">{EVAL_NOTE}</p></>)}</Async>
            </Card>
            <div className="mt"><AgentCard log={d.log} note="Provides future skill trends to the Skill Gap Agent and the Recommendation Agent" /></div>
          </>
        )
      }}</Async>
    </>
  )
}
