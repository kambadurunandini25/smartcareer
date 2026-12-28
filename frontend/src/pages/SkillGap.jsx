import { Link } from 'react-router-dom'
import { ArrowRight, Bot, CheckCircle2, Gauge, ShieldAlert, Telescope } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useDebounce } from '../hooks/useDebounce'
import { useApp } from '../context/AppContext'
import { Async, Badge, Card, ChartTooltipStyle, PageHeader, ScoreRing, StatCard } from '../components/ui'
import { AgentCard } from '../components/ForecastParts'
import { GapTable, PriorityBadge } from '../components/StudentParts'
import SkillEditor from '../components/SkillEditor'

export default function SkillGap() {
  const { askCounsellor, profile, updateProfile } = useApp()
  const opts = useAsync(api.studentOptions, [])
  const live = useDebounce({ target_role: profile.target_role, skills: profile.skills, interests: profile.interests }, 250)
  const gap = useAsync(() => api.studentGap(live), [JSON.stringify(live)])

  return (
    <>
      <PageHeader title="Skill Gap Analysis" subtitle="Module 8 - The Skill Gap Agent compares your skills with what employers ask for today and with skills that are rising for the future. Results update as you edit." actions={<button className="btn btn-outline" onClick={() => askCounsellor('What are my biggest skill gaps?')}><Bot size={16} /> Ask the Counsellor</button>} />
      <div className="grid split">
        <div className="grid">
          <Card title="1. Target job role">
            <select value={profile.target_role} onChange={(e) => updateProfile({ target_role: e.target.value })} aria-label="Target role">
              {(opts.data?.roles || [profile.target_role]).map((r) => <option key={r}>{r}</option>)}
            </select>
          </Card>
          <Card title="2. Your current skills" subtitle="Beginner = 1, Intermediate = 2, Advanced = 3">
            <SkillEditor skills={profile.skills} onChange={(skills) => updateProfile({ skills })} suggestions={opts.data?.skills || []} />
          </Card>
        </div>

        <div style={{ minWidth: 0 }}>
          <Async state={gap} loadingText="The Skill Gap Agent is working...">{(r) => (
            <>
              <div className="grid gap-top">
                <Card title="Career readiness"><div style={{ display: 'grid', placeItems: 'center' }}><ScoreRing value={r.readiness_score} label="ready now" tone={r.readiness_score >= 70 ? '#38d9a9' : r.readiness_score >= 40 ? '#f59f00' : '#e8590c'} /></div></Card>
                <div className="grid" style={{ alignContent: 'start' }}>
                  <StatCard icon={ShieldAlert} tone="pink" label="Skill-gap score" value={`${r.gap_score}`} hint="0 = no gap, 100 = every requirement missing" />
                  <StatCard icon={Gauge} tone="blue" label="Requirements met" value={`${r.match_pct}%`} hint={`${r.skills_have.length} of ${r.requirements.length} current requirements`} />
                  <StatCard icon={Telescope} tone="mint" label="Future readiness" value={r.future_readiness_score === null ? 'n/a' : `${r.future_readiness_score}%`} hint="Rising skills you already know" />
                </div>
              </div>

              <Card className="mt-sm" title="Required level vs your level" subtitle={`Based on ${r.postings_analysed.toLocaleString()} ${r.target_role} postings. 0 = none, 1 = Beginner, 2 = Intermediate, 3 = Advanced`}>
                <div className="chart-box"><ResponsiveContainer>
                  <BarChart data={r.requirements.slice(0, 12).map((d) => ({ skill: d.skill, Required: d.required_level, You: d.student_level }))}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" vertical={false} /><XAxis dataKey="skill" tick={{ fontSize: 10 }} interval={0} angle={-25} textAnchor="end" height={60} />
                    <YAxis domain={[0, 3]} ticks={[0, 1, 2, 3]} tick={{ fontSize: 11 }} /><Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 12 }} />
                    <Bar dataKey="Required" fill="#a29bfe" radius={[6, 6, 0, 0]} /><Bar dataKey="You" fill="#38d9a9" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer></div>
              </Card>

              <Card className="mt-sm" title={<span style={{ color: 'var(--on-mint)' }}><CheckCircle2 size={16} style={{ verticalAlign: -3 }} /> Skills you already have</span>}>
                <div className="chips">{r.skills_have.length ? r.skills_have.map((s) => <Badge key={s.skill} tone="mint">{s.skill}</Badge>) : <span className="muted small">No requirement is fully met yet - add your skills on the left.</span>}</div>
                {r.extra_skills.length > 0 && <p className="tiny muted mt-sm">Other skills you listed (not among this role's main requirements): {r.extra_skills.join(', ')}</p>}
              </Card>

              <Card className="mt-sm" title="Current skill gaps" subtitle="Required today by employers for this role">
                <GapTable rows={r.current_gaps} empty="No current gaps - you meet every current requirement." />
              </Card>
              <Card className="mt-sm" title="Future skill gaps" subtitle="Not standard yet, but growing fast in job postings (from the Forecasting Agent)">
                <GapTable rows={r.future_gaps} empty="No future gaps found for this role." />
              </Card>
              <Card className="mt-sm" title="Priority skills" subtitle="What to learn first - ranked by how common, how fast growing and how big the gap">
                {r.priority_skills.length === 0 ? <p className="muted small">Nothing to prioritize.</p> : (
                  <ol className="step-list">{r.priority_skills.map((g, i) => (
                    <li key={g.skill}><span className="n">{i + 1}</span><div><strong className="small">{g.skill}</strong><p className="tiny muted">{g.kind === 'current' ? 'Current requirement' : 'Future requirement'} - in {g.share_pct}% of postings</p></div><PriorityBadge value={g.priority} /></li>
                  ))}</ol>
                )}
              </Card>
              <div style={{ marginTop: 18, textAlign: 'right' }}><Link to="/recommendations" className="btn btn-primary">See skill recommendations <ArrowRight size={16} /></Link></div>
              <div className="mt-sm"><AgentCard name="Skill Gap Agent" log={r.log} note="Uses the Forecasting Agent's future skill outlook" /></div>
            </>
          )}</Async>
        </div>
      </div>
    </>
  )
}
