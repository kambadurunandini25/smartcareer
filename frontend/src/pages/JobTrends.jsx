import { useMemo, useState } from 'react'
import { ArrowDownRight, ArrowUpRight, Building2, Crown, MapPin, Search, TrendingUp } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { Async, Badge, Card, CHART_COLORS, ChartTooltipStyle, EmptyState, PageHeader, StatCard } from '../components/ui'

const EMPTY = { role: '', location: '', industry: '', experience_level: '', employment_type: '' }
const LABELS = { role: 'Job role', location: 'Location', industry: 'Industry', experience_level: 'Experience', employment_type: 'Employment type' }

function Growth({ v }) {
  if (v === null || v === undefined) return <span className="muted">n/a</span>
  const up = v >= 0
  return <span className={up ? 'growth-up' : ''} style={up ? undefined : { color: 'var(--on-red)', fontWeight: 700 }}>{up ? <ArrowUpRight size={14} style={{ verticalAlign: -2 }} /> : <ArrowDownRight size={14} style={{ verticalAlign: -2 }} />}{Math.abs(v)}%</span>
}

function BarCard({ title, subtitle, data, color }) {
  return (
    <Card title={title} subtitle={subtitle}>
      <div className="chart-box sm"><ResponsiveContainer>
        <BarChart data={data} layout="vertical" margin={{ left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" horizontal={false} /><XAxis type="number" tick={{ fontSize: 11 }} /><YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={125} />
          <Tooltip contentStyle={ChartTooltipStyle} formatter={(v, n, p) => [`${v.toLocaleString()} openings (${p.payload.share}%)`, '']} />
          <Bar dataKey="openings" radius={[0, 8, 8, 0]}>{data.map((_, i) => <Cell key={i} fill={i === 0 ? '#6c5ce7' : color} />)}</Bar>
        </BarChart>
      </ResponsiveContainer></div>
    </Card>
  )
}

export default function JobTrends() {
  const [f, setF] = useState(EMPTY)
  const [q, setQ] = useState('')
  const trend = useAsync(() => api.trendOverview(f), [JSON.stringify(f)])
  const opts = trend.data?.filters
  const active = Object.values(f).some(Boolean)
  const rows = useMemo(() => (trend.data?.roles || []).filter((r) => r.name.toLowerCase().includes(q.toLowerCase())), [trend.data, q])

  return (
    <>
      <PageHeader title="Job Market Trends" subtitle="Module 4 - Which roles, locations and industries have the most openings, and how demand changes over time. An opening = one job posting in the cleaned dataset." />
      <Card>
        <div className="filters filters-5">
          {Object.keys(LABELS).map((k) => (
            <label className="field" key={k}>{LABELS[k]}
              <select value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })}><option value="">All</option>{(opts?.[k] || []).map((o) => <option key={o}>{o}</option>)}</select>
            </label>
          ))}
          <button className="btn btn-outline" disabled={!active} onClick={() => setF(EMPTY)}>Reset</button>
        </div>
      </Card>

      <Async state={trend}>{(t) => t.total === 0 ? (
        <Card className="mt"><EmptyState title="No openings match these filters" text="Try removing a filter." /></Card>
      ) : (
        <>
          <div className="grid grid-4 mt">
            <StatCard icon={TrendingUp} tone="purple" label="Total openings" value={t.total} hint={t.kpis.period} />
            <StatCard icon={Crown} tone="blue" label="Most openings (role)" value={t.kpis.top_role} hint={`${t.kpis.top_role_share}% of openings - fastest growing: ${t.kpis.fastest_role}`} />
            <StatCard icon={MapPin} tone="mint" label="Top location" value={t.kpis.top_location} />
            <StatCard icon={Building2} tone="pink" label="Top industry" value={t.kpis.top_industry} />
          </div>

          <div className="grid grid-2 mt">
            <BarCard title="Openings by job role" subtitle="Which roles are hiring most" data={t.roles} color="#a29bfe" />
            <Card title="Demand over time" subtitle="Openings posted per month">
              <div className="chart-box sm"><ResponsiveContainer>
                <LineChart data={t.over_time.series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" /><XAxis dataKey="month" tick={{ fontSize: 11 }} interval={5} /><YAxis tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 11 }} />
                  <Line dataKey="Total" stroke="#1e2a4a" strokeWidth={3} dot={false} style={{ stroke: 'var(--navy)' }} />
                  {t.over_time.roles.map((r, i) => <Line key={r} dataKey={r} stroke={CHART_COLORS[i % 6]} strokeWidth={1.8} dot={false} />)}
                </LineChart>
              </ResponsiveContainer></div>
            </Card>
            <BarCard title="Openings by location" subtitle="Where the jobs are" data={t.locations} color="#4dabf7" />
            <BarCard title="Openings by industry" subtitle="Which industries hire most" data={t.industries} color="#38d9a9" />
          </div>

          <Card className="mt" title="Job-role demand table" subtitle="Growth compares the last 12 months with the 12 months before"
            action={<div className="search-wrap" style={{ width: 220 }}><Search size={16} /><input value={q} placeholder="Search a role..." onChange={(e) => setQ(e.target.value)} aria-label="Search role" /></div>}>
            <div className="table-wrap"><table>
              <thead><tr><th>Job role</th><th>Openings</th><th>Share</th><th>Growth (12 mo)</th><th>Typical salary (LPA)</th></tr></thead>
              <tbody>
                {rows.length === 0 && <tr className="empty-row"><td colSpan={5}>No role matches your search.</td></tr>}
                {rows.map((r) => (
                  <tr key={r.name}><td><strong>{r.name}</strong></td><td>{r.openings.toLocaleString()}</td><td><Badge tone="purple">{r.share}%</Badge></td><td><Growth v={r.growth_pct} /></td><td>{r.salary_lpa ? `${r.salary_lpa.min} - ${r.salary_lpa.max}` : 'n/a'}</td></tr>
                ))}
              </tbody>
            </table></div>
          </Card>
        </>
      )}</Async>
    </>
  )
}
