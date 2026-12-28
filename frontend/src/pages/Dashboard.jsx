import { Link, useNavigate } from 'react-router-dom'
import { Briefcase, Database, Flame, Gauge, ListChecks, Target } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Async, Badge, Card, CHART_COLORS, ChartTooltipStyle, PageHeader, StatCard } from '../components/ui'
import { TREND_TONE } from '../components/ForecastParts'

const STATUS_COLOR = { have: '#38d9a9', below: '#ffc078', missing: '#f59fb5' }

export default function Dashboard() {
  const { sessionRole } = useApp()
  return sessionRole === 'admin' ? <AdminDashboard /> : <StudentDashboard />
}

function AdminDashboard() {
  const dataset = useAsync(api.dataStatus, [])
  const trend = useAsync(() => api.trendOverview({}), [])
  const skills = useAsync(api.skillForecasts, [])

  return (
    <>
      <PageHeader title="Admin dashboard" subtitle="Manage the job-market dataset and review aggregate demand trends."
        actions={<Link to="/data" className="btn btn-primary btn-sm"><Database size={15} /> Manage job data</Link>} />
      <div className="grid grid-4">
        <Async state={dataset}>{(d) => <StatCard icon={Database} tone="purple" label="Current dataset" value={d.loaded ? d.clean_rows.toLocaleString() : 0} hint={d.loaded ? d.source : 'No dataset loaded'} />}</Async>
        <Async state={trend}>{(t) => <StatCard icon={Briefcase} tone="blue" label="Job roles analysed" value={t.roles.length} hint={`${t.total.toLocaleString()} job openings`} />}</Async>
        <Async state={skills}>{(s) => <StatCard icon={Flame} tone="mint" label="Emerging skills" value={s.summary.Emerging} hint="Fast-growing market demand" />}</Async>
        <Async state={dataset}>{(d) => <StatCard icon={ListChecks} tone="pink" label="Dataset skills found" value={d.loaded ? d.skills_found : 0} hint={d.loaded ? `${d.raw_rows.toLocaleString()} source rows` : 'Load a dataset to begin'} />}</Async>
      </div>

      <div className="grid grid-2 mt">
        <Card title="Job demand trend" subtitle="Openings posted per month - top roles">
          <Async state={trend}>{(t) => (
            <div className="chart-box"><ResponsiveContainer><LineChart data={t.over_time.series}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" /><XAxis dataKey="month" tick={{ fontSize: 11 }} interval={5} /><YAxis tick={{ fontSize: 11 }} />
              <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 11 }} />
              {t.over_time.roles.slice(0, 5).map((role, i) => <Line key={role} dataKey={role} stroke={CHART_COLORS[i]} strokeWidth={2} dot={false} />)}
            </LineChart></ResponsiveContainer></div>
          )}</Async>
        </Card>
        <Card title="Top trending skills" subtitle="Predicted demand growth, next 12 months (%)">
          <Async state={skills}>{(s) => s.insufficient ? <p className="muted small">Skill predictions need at least 12 months of posting dates (the loaded dataset has {s.history_months}).</p> : (
            <div className="chart-box"><ResponsiveContainer><BarChart data={[...s.skills].sort((a, b) => b.growth_pct - a.growth_pct).slice(0, 8)} layout="vertical" margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" horizontal={false} /><XAxis type="number" tick={{ fontSize: 11 }} unit="%" /><YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} width={110} />
              <Tooltip contentStyle={ChartTooltipStyle} formatter={(value) => `+${value}%`} /><Bar dataKey="growth_pct" name="Growth" fill="#6c5ce7" radius={[0, 8, 8, 0]} />
            </BarChart></ResponsiveContainer></div>
          )}</Async>
        </Card>
      </div>
    </>
  )
}

function StudentDashboard() {
  const { profile, updateProfile, account } = useApp()
  const navigate = useNavigate()
  const key = [profile.target_role, JSON.stringify(profile.skills)]
  const trend = useAsync(() => api.trendOverview({}), [])
  const skills = useAsync(api.skillForecasts, [])
  const gap = useAsync(() => api.studentGap(profile), key)
  const paths = useAsync(() => api.careerPaths(profile), key)
  const g = gap.data
  const donut = g ? [
    { name: 'Requirements met', value: g.skills_have.length, color: STATUS_COLOR.have },
    { name: 'Below level', value: g.current_gaps.filter((x) => x.status === 'below').length, color: STATUS_COLOR.below },
    { name: 'Missing', value: g.current_gaps.filter((x) => x.status === 'missing').length, color: STATUS_COLOR.missing },
  ].filter((d) => d.value > 0) : []
  const choose = (role) => { updateProfile({ target_role: role }); navigate('/skill-gap') }

  return (
    <>
      <PageHeader title={`Welcome back, ${account?.role === 'admin' ? 'Administrator' : account?.name || profile.name || 'Student'}!`} subtitle={`Your career snapshot for ${profile.target_role}, calculated from the job-posting dataset (prototype data).`} />
      <div className="grid grid-4">
        <StatCard icon={Briefcase} tone="purple" label="Job roles analysed" value={trend.data ? trend.data.roles.length : '...'} hint={trend.data ? `${trend.data.total.toLocaleString()} job openings` : ''} />
        <StatCard icon={Flame} tone="blue" label="Emerging skills" value={skills.data ? skills.data.summary.Emerging : '...'} hint="Fast-growing demand" />
        <StatCard icon={Gauge} tone="mint" label="Career readiness" value={g ? `${g.readiness_score}%` : '...'} hint={profile.target_role} />
        <StatCard icon={ListChecks} tone="pink" label="Skills to improve" value={g ? g.current_gaps.length + g.future_gaps.length : '...'} hint={g ? `${g.current_gaps.length} now, ${g.future_gaps.length} for the future` : ''} />
      </div>

      <div className="grid grid-2 mt">
        <Card title="Job demand trend" subtitle="Openings posted per month - top roles">
          <Async state={trend}>{(t) => (
            <div className="chart-box"><ResponsiveContainer><LineChart data={t.over_time.series}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" /><XAxis dataKey="month" tick={{ fontSize: 11 }} interval={5} /><YAxis tick={{ fontSize: 11 }} />
              <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 11 }} />
              {t.over_time.roles.slice(0, 5).map((r, i) => <Line key={r} dataKey={r} stroke={CHART_COLORS[i]} strokeWidth={2} dot={false} />)}
            </LineChart></ResponsiveContainer></div>
          )}</Async>
        </Card>
        <Card title="Top trending skills" subtitle="Predicted demand growth, next 12 months (%)">
          <Async state={skills}>{(s) => s.insufficient ? <p className="muted small">Skill predictions need at least 12 months of posting dates (the loaded dataset has {s.history_months}).</p> : (
            <div className="chart-box"><ResponsiveContainer><BarChart data={[...s.skills].sort((a, b) => b.growth_pct - a.growth_pct).slice(0, 8)} layout="vertical" margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" horizontal={false} /><XAxis type="number" tick={{ fontSize: 11 }} unit="%" /><YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} width={110} />
              <Tooltip contentStyle={ChartTooltipStyle} formatter={(v) => `+${v}%`} /><Bar dataKey="growth_pct" name="Growth" fill="#6c5ce7" radius={[0, 8, 8, 0]} />
            </BarChart></ResponsiveContainer></div>
          )}</Async>
        </Card>
        <Card title={`Skill demand for ${profile.target_role}`} subtitle="% of postings mentioning each skill - green = you meet it, amber = below level, pink = missing">
          <Async state={gap}>{(r) => (
            <div className="chart-box"><ResponsiveContainer><BarChart data={r.requirements.slice(0, 10)}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" vertical={false} /><XAxis dataKey="skill" tick={{ fontSize: 10 }} interval={0} angle={-30} textAnchor="end" height={70} /><YAxis tick={{ fontSize: 11 }} unit="%" />
              <Tooltip contentStyle={ChartTooltipStyle} /><Bar dataKey="share_pct" name="Share of postings" radius={[8, 8, 0, 0]}>{r.requirements.slice(0, 10).map((x) => <Cell key={x.skill} fill={STATUS_COLOR[x.status]} />)}</Bar>
            </BarChart></ResponsiveContainer></div>
          )}</Async>
        </Card>
        <Card title="Career readiness" subtitle={`Requirements for ${profile.target_role}`}>
          {g ? (
            <div className="chart-box" style={{ position: 'relative' }}>
              <ResponsiveContainer><PieChart>
                <Pie data={donut} dataKey="value" nameKey="name" innerRadius={70} outerRadius={105} paddingAngle={3}>{donut.map((d) => <Cell key={d.name} fill={d.color} />)}</Pie>
                <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart></ResponsiveContainer>
              <div style={{ position: 'absolute', top: '40%', left: 0, right: 0, textAlign: 'center', pointerEvents: 'none' }}><strong style={{ fontSize: '1.9rem' }}>{g.readiness_score}%</strong><p className="tiny muted">ready</p></div>
            </div>
          ) : <p className="muted">Loading...</p>}
        </Card>
      </div>

      <h2 className="mt">Recommended Career Paths</h2>
      <p className="muted small" style={{ marginBottom: 14 }}>Ranked by how well your skills fit and how demand is predicted to change.</p>
      <Async state={paths}>{(p) => (
        <div className="grid grid-3">{p.paths.slice(0, 6).map((c) => (
          <div key={c.role} className="card hover role-card">
            <div className="role-meta"><h3>{c.role}</h3><Badge tone={TREND_TONE[c.trend]}>{c.trend}</Badge></div>
            <div className="metric"><span className="muted">Your skill fit</span><strong>{c.fit_pct}%</strong></div>
            <div className="metric"><span className="muted">Openings (last 12 mo)</span><strong>{c.openings_12m.toLocaleString()}</strong></div>
            <div className="metric"><span className="muted">Predicted next 12 mo</span><strong>{c.predicted_12m.toLocaleString()} ({c.growth_pct > 0 ? '+' : ''}{c.growth_pct}%)</strong></div>
            <div className="metric"><span className="muted">Typical salary</span><strong>{c.salary_lpa ? `${c.salary_lpa.min}-${c.salary_lpa.max} LPA` : 'n/a'}</strong></div>
            <div className="chips mt-sm">{c.top_skills.map((s) => <Badge key={s} tone="purple">{s}</Badge>)}</div>
            <p className="small muted mt-sm"><strong style={{ color: 'var(--navy)' }}>Outlook:</strong> {c.outlook}</p>
            <button className="btn btn-outline btn-sm mt-sm" onClick={() => choose(c.role)}><Target size={14} /> Analyze this role</button>
          </div>
        ))}</div>
      )}</Async>
    </>
  )
}
