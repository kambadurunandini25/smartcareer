import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Bot, Clock, Gauge, TrendingUp } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Async, Badge, Card, PageHeader, ProgressBar } from '../components/ui'
import { AgentCard, LABEL_TONE } from '../components/ForecastParts'
import { Growth, PriorityBadge, StatusToggle } from '../components/StudentParts'

export default function Recommendations() {
  const { askCounsellor, profile, skillStatus, setStatus } = useApp()
  const [filter, setFilter] = useState('All')
  const recs = useAsync(() => api.studentRecs(profile), [profile.target_role, JSON.stringify(profile.skills), JSON.stringify(profile.interests)])

  return (
    <>
      <PageHeader title="Skill Recommendations" subtitle={`Module 9 - The Recommendation Agent ranks the skills you should learn for ${profile.target_role} and explains why.`}
        actions={<><button className="btn btn-outline" onClick={() => askCounsellor('Why is my top skill recommended?')}><Bot size={16} /> Ask the Counsellor</button><Link to="/roadmap" className="btn btn-primary">Build my roadmap <ArrowRight size={16} /></Link></>} />
      <Async state={recs} loadingText="The Recommendation Agent is working...">{(d) => {
        const list = d.recommendations
        const shown = list.filter((r) => filter === 'All' || r.priority === filter || r.type === filter)
        const done = list.filter((r) => skillStatus[r.skill] === 'Completed').length
        const going = list.filter((r) => skillStatus[r.skill] === 'In Progress').length
        return (
          <>
            <Card>
              <div className="metric" style={{ marginTop: 0 }}><strong>Learning progress</strong><span className="muted small">{done} completed - {going} in progress - {list.length - done - going} not started</span></div>
              <ProgressBar value={list.length ? (done / list.length) * 100 : 0} tone="mint" label="Recommendation progress" />
              <div className="tabs mt-sm">{['All', 'High', 'Medium', 'Low', 'Current gap', 'Future gap'].map((f) => <button key={f} className={`tab ${filter === f ? 'on' : ''}`} onClick={() => setFilter(f)}>{f === 'All' ? 'All skills' : ['High', 'Medium', 'Low'].includes(f) ? `${f} priority` : f + 's'}</button>)}</div>
            </Card>
            {list.length === 0 && <Card className="mt"><p className="muted" style={{ textAlign: 'center' }}>You meet every requirement for this role. Try a different target role.</p></Card>}
            <div className="grid grid-3 mt">
              {shown.map((r, i) => (
                <div key={r.skill} className="card hover rec-card">
                  <div className="rec-top">
                    <div><h3>#{list.indexOf(r) + 1} {r.skill}</h3><p className="tiny muted">{r.category} - {r.type}</p></div>
                    <PriorityBadge value={r.priority} />
                  </div>
                  <div><div className="metric" style={{ marginTop: 0 }}><span className="muted small">Recommendation score</span><strong>{r.score}</strong></div><ProgressBar value={r.score} tone={r.priority === 'High' ? 'red' : r.priority === 'Medium' ? 'amber' : 'blue'} label={`${r.skill} score`} /></div>
                  <div className="rec-stats">
                    <div><TrendingUp size={14} color="#6c5ce7" /><strong>{r.role_share_pct}%</strong><span className="tiny muted">of role postings</span></div>
                    <div><Clock size={14} color="#4dabf7" /><strong>{r.weeks} wk</strong><span className="tiny muted">to learn</span></div>
                    <div><Gauge size={14} color="#38d9a9" /><strong>{r.difficulty}</strong><span className="tiny muted">difficulty</span></div>
                  </div>
                  <p className="small">Predicted growth: <Growth v={r.growth_pct} /> {r.demand_label && <Badge tone={LABEL_TONE[r.demand_label]}>{r.demand_label}</Badge>}</p>
                  <p className="reason"><strong>Why learn it:</strong> {r.reason}</p>
                  <StatusToggle value={skillStatus[r.skill] || 'Not Started'} onChange={(s) => setStatus(r.skill, s)} />
                </div>
              ))}
            </div>
            <div className="mt"><AgentCard name="Recommendation Agent" log={d.log} note="Uses the Skill Gap Agent's gaps and the Forecasting Agent's future demand" /></div>
          </>
        )
      }}</Async>
    </>
  )
}
