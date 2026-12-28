import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Bot, Check, Clock, FlaskConical, Flag, Hourglass, ListTodo, PartyPopper, Percent, CheckCircle2 } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Async, Badge, Card, PageHeader, ProgressBar, StatCard } from '../components/ui'
import { AgentCard } from '../components/ForecastParts'
import { PriorityBadge, StatusToggle } from '../components/StudentParts'

export default function Roadmap() {
  const { askCounsellor, profile, skillStatus, setStatus } = useApp()
  const [hours, setHours] = useState(10)
  const road = useAsync(() => api.studentRoadmap(profile, hours), [profile.target_role, JSON.stringify(profile.skills), JSON.stringify(profile.interests), hours])

  return (
    <>
      <PageHeader title="Learning Roadmap" subtitle={`Module 10 - A phased plan for ${profile.target_role}, ordered so each skill builds on the one before. Mark each skill as you learn.`}
        actions={<><button className="btn btn-outline" onClick={() => askCounsellor('How much of my roadmap have I completed?')}><Bot size={16} /> Ask the Counsellor</button><label className="field" style={{ minWidth: 190 }}>Study time per week<select value={hours} onChange={(e) => setHours(Number(e.target.value))}>{[5, 10, 15, 20, 30].map((h) => <option key={h} value={h}>{h} hours / week</option>)}</select></label></>} />
      <Async state={road} loadingText="Building your roadmap...">{(r) => {
        const skills = r.phases.flatMap((p) => p.skills)
        const done = skills.filter((s) => skillStatus[s.skill] === 'Completed').length
        const going = skills.filter((s) => skillStatus[s.skill] === 'In Progress').length
        const pct = skills.length ? Math.round((done / skills.length) * 100) : 0
        return (
          <>
            {r.already_ready && <div className="banner" style={{ background: 'var(--mint-light)', color: 'var(--on-mint)', marginBottom: 14 }}><PartyPopper size={18} /><span>You already meet every current requirement for this role. Build the portfolio project below, or pick a more advanced target role.</span></div>}
            <div className="grid grid-4">
              <StatCard icon={Percent} tone="purple" label="Roadmap progress" value={`${pct}%`} hint={`${done} of ${skills.length} skills completed`} />
              <StatCard icon={CheckCircle2} tone="mint" label="Completed" value={done} />
              <StatCard icon={ListTodo} tone="blue" label="In progress / not started" value={`${going} / ${skills.length - done - going}`} />
              <StatCard icon={Hourglass} tone="pink" label="Estimated duration" value={`${r.total_weeks} wk`} hint={`at ${r.hours_per_week} hours per week`} />
            </div>
            <Card className="mt-sm"><ProgressBar value={pct} tone="purple" label="Roadmap progress" /></Card>

            <div className="timeline mt">
              {r.phases.map((p) => {
                const ps = p.skills, pd = ps.filter((s) => skillStatus[s.skill] === 'Completed').length
                const state = ps.length && pd === ps.length ? 'done' : ps.some((s) => skillStatus[s.skill] && skillStatus[s.skill] !== 'Not Started') ? 'progress' : ''
                return (
                  <div key={p.phase} className={`t-item ${state}`}>
                    <div className="t-dot">{state === 'done' ? <Check size={14} /> : p.phase}</div>
                    <Card title={`Phase ${p.phase}: ${p.name}`} subtitle={<span>{p.objective} - <Clock size={12} style={{ verticalAlign: -1 }} /> about {p.weeks} weeks</span>}
                      action={ps.length > 0 && <Badge tone={state === 'done' ? 'mint' : state === 'progress' ? 'purple' : 'gray'}>{pd}/{ps.length} done</Badge>}>
                      {ps.map((s) => (
                        <div key={s.skill} className="topic" style={{ cursor: 'default', flexDirection: 'column' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10, flexWrap: 'wrap', width: '100%' }}>
                            <div><span className={`topic-title ${skillStatus[s.skill] === 'Completed' ? 'checked' : ''}`} style={skillStatus[s.skill] === 'Completed' ? { textDecoration: 'line-through', color: 'var(--muted)' } : undefined}>{s.skill}</span>{' '}
                              <PriorityBadge value={s.priority} /> <Badge tone={s.type === 'Future gap' ? 'mint' : 'gray'}>{s.type}</Badge></div>
                            <span className="tiny muted">{s.weeks} wk - {s.difficulty}</span>
                          </div>
                          <ul className="small muted" style={{ margin: '6px 0', paddingLeft: 18 }}>{s.topics.map((t) => <li key={t}>{t}</li>)}</ul>
                          <p className="small"><FlaskConical size={13} style={{ verticalAlign: -2 }} /> <strong>Practice:</strong> {s.activity}</p>
                          {s.prerequisites.length > 0 && <p className="tiny muted">Builds on: {s.prerequisites.join(', ')}</p>}
                          <div style={{ width: '100%', marginTop: 8 }}><StatusToggle value={skillStatus[s.skill] || 'Not Started'} onChange={(v) => setStatus(s.skill, v)} /></div>
                        </div>
                      ))}
                      {p.project && (
                        <div className="topic" style={{ cursor: 'default', flexDirection: 'column' }}>
                          <p className="topic-title"><Flag size={14} style={{ verticalAlign: -2 }} /> {p.project.title}</p>
                          <p className="small muted">Use your new skills: {p.project.uses}</p>
                          <ol className="small" style={{ margin: '6px 0 0', paddingLeft: 18 }}>{p.project.steps.map((x) => <li key={x}>{x}</li>)}</ol>
                        </div>
                      )}
                    </Card>
                  </div>
                )
              })}
            </div>
            <p className="muted small mt">Your progress is saved in this browser. <Link to="/recommendations" style={{ color: 'var(--on-purple)', fontWeight: 700 }}>See why each skill was recommended</Link>.</p>
            <div className="mt"><AgentCard name="Recommendation Agent (feeds the roadmap)" log={r.log} note="The roadmap is built from the Recommendation Agent's ranked skills" /></div>
          </>
        )
      }}</Async>
    </>
  )
}
