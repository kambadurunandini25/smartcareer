import { useMemo, useState } from 'react'
import { Plus, Search, Sparkles, Trash2 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Async, Badge, Card, CHART_COLORS, ChartTooltipStyle, PageHeader, StatCard } from '../components/ui'
import { Layers, ListChecks, Tags } from 'lucide-react'

const EXAMPLE = 'Looking for a Java developer with Spring Boot, SQL and Docker experience.'

function Highlighted({ text, spans }) {
  const parts = []; let pos = 0
  spans.forEach((s) => { parts.push(text.slice(pos, s.start)); parts.push(<mark className="hl" key={s.start} title={s.skill}>{text.slice(s.start, s.end)}</mark>); pos = s.end })
  parts.push(text.slice(pos))
  return <p className="small" style={{ lineHeight: 1.9 }}>{parts}</p>
}

function Demo() {
  const [text, setText] = useState(EXAMPLE)
  const [res, setRes] = useState(null)
  const [err, setErr] = useState('')
  const run = async () => { setErr(''); try { setRes(await api.extractText(text)) } catch (e) { setErr(e.message) } }
  return (
    <Card title="Try the extractor" subtitle="Keyword and phrase matching against the skill dictionary">
      <textarea value={text} onChange={(e) => setText(e.target.value)} style={{ minHeight: 90 }} aria-label="Job description" />
      <button className="btn btn-primary mt-sm" onClick={run} disabled={text.trim().length < 5}><Sparkles size={16} /> Extract skills</button>
      {err && <p className="small" style={{ color: 'var(--on-red)' }}>{err}</p>}
      {res && (
        <div className="fade-in mt-sm">
          <Highlighted text={text} spans={res.spans} />
          <p className="small mt-sm"><strong>Extracted:</strong> {res.skills.length ? res.skills.map((s) => s.skill).join(' | ') : 'no skills found'}</p>
        </div>
      )}
    </Card>
  )
}

function DictionaryManager({ onChange, prefill, setPrefill }) {
  const { runAsAdmin } = useApp()
  const dict = useAsync(api.getDictionary, [])
  const [q, setQ] = useState('')
  const [err, setErr] = useState('')
  const [form, setForm] = useState({ name: '', aliases: '', category: 'Other' })
  const f = prefill || form
  const setF = (v) => { setPrefill(null); setForm(v) }
  const add = async () => {
    setErr('')
    try {
      await runAsAdmin(() => api.addSkill({ name: f.name.trim(), aliases: f.aliases.split(',').map((a) => a.trim()).filter(Boolean), category: f.category || 'Other' }))
      setPrefill(null); setForm({ name: '', aliases: '', category: 'Other' }); dict.reload(); onChange()
    } catch (e) { setErr(e.message) }
  }
  const remove = async (name) => { if (window.confirm(`Remove "${name}" from the dictionary?`)) { try { await runAsAdmin(() => api.deleteSkill(name)); dict.reload(); onChange() } catch (e) { setErr(e.message) } } }

  return (
    <Card title="Skill dictionary" subtitle="Configurable (admin login required to change it) - add a skill and every posting is re-analysed immediately">
      <div className="form-grid" style={{ gridTemplateColumns: '1fr 1.4fr 1fr auto', alignItems: 'end' }}>
        <label className="field">New skill<input value={f.name} placeholder="e.g. Django" onChange={(e) => setF({ ...f, name: e.target.value })} /></label>
        <label className="field">Other spellings (comma separated)<input value={f.aliases} placeholder="e.g. django framework, django rest" onChange={(e) => setF({ ...f, aliases: e.target.value })} /></label>
        <label className="field">Category<input list="cats" value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })} />
          <datalist id="cats">{(dict.data?.categories || []).map((c) => <option key={c} value={c} />)}</datalist></label>
        <button className="btn btn-primary" onClick={add} disabled={!f.name.trim()}><Plus size={16} /> Add skill</button>
      </div>
      {err && <p className="small" style={{ color: 'var(--on-red)' }}>{err}</p>}
      <div className="search-wrap mt-sm"><Search size={16} /><input value={q} placeholder="Search the dictionary..." onChange={(e) => setQ(e.target.value)} aria-label="Search dictionary" /></div>
      <Async state={dict}>{(d) => (
        <div className="table-wrap mt-sm" style={{ maxHeight: 340, overflowY: 'auto' }}><table>
          <thead><tr><th>Skill</th><th>Category</th><th>Spellings recognised</th><th></th></tr></thead>
          <tbody>{d.skills.filter((s) => s.name.toLowerCase().includes(q.toLowerCase()) || s.aliases.some((a) => a.includes(q.toLowerCase()))).map((s) => (
            <tr key={s.name}><td><strong>{s.name}</strong> {!s.is_core && <Badge tone="amber">custom</Badge>}</td><td>{s.category}</td>
              <td><div className="chips">{s.aliases.slice(0, 6).map((a) => <Badge key={a} tone="gray">{a}</Badge>)}{s.aliases.length > 6 && <span className="tiny muted">+{s.aliases.length - 6}</span>}</div></td>
              <td><button className="x-btn" onClick={() => remove(s.name)} aria-label={`Remove ${s.name}`}><Trash2 size={14} /></button></td></tr>
          ))}</tbody>
        </table></div>
      )}</Async>
    </Card>
  )
}

export default function SkillExtraction() {
  const an = useAsync(api.skillAnalytics, [])
  const [prefill, setPrefill] = useState(null)
  const [view, setView] = useState('role')
  const [role, setRole] = useState('Java Developer')
  const [industry, setIndustry] = useState('IT Services')
  const [picked, setPicked] = useState(null)

  const trend = useMemo(() => {
    const d = an.data
    if (!d) return { rows: [], skills: [] }
    const skills = picked || d.top_skills.slice(0, 5).map((s) => s.skill)
    return { skills, rows: d.months.map((m, i) => ({ month: m, ...Object.fromEntries(skills.map((s) => [s, d.monthly[s]?.[i] || 0])) })) }
  }, [an.data, picked])

  return (
    <>
      <PageHeader title="Skill Extraction" subtitle="Module 3 - Skills are identified in every job description using keyword and phrase matching, then counted by role, industry and time." />
      <Async state={an} loadingText="Analysing skills...">{(d) => (
        <>
          <div className="grid grid-3">
            <StatCard icon={ListChecks} tone="purple" label="Postings analysed" value={d.total_postings} />
            <StatCard icon={Tags} tone="blue" label="Different skills found" value={d.unique_skills} />
            <StatCard icon={Layers} tone="mint" label="Skills per posting (avg)" value={d.avg_skills_per_posting} />
          </div>
          <div className="grid grid-2 mt"><Demo />
            <Card title="Most demanded skills" subtitle="Share of all postings that mention each skill (%)">
              <div className="chart-box sm"><ResponsiveContainer>
                <BarChart data={d.top_skills.slice(0, 10)} layout="vertical" margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" horizontal={false} /><XAxis type="number" tick={{ fontSize: 11 }} unit="%" /><YAxis type="category" dataKey="skill" tick={{ fontSize: 11 }} width={110} />
                  <Tooltip contentStyle={ChartTooltipStyle} formatter={(v, n, p) => [`${v}% (${p.payload.count} postings)`, 'Share']} /><Bar dataKey="pct" fill="#6c5ce7" radius={[0, 8, 8, 0]} />
                </BarChart>
              </ResponsiveContainer></div>
            </Card>
          </div>

          <Card className="mt" title="Skill frequency analysis" action={
            <div className="tabs">{[['role', 'By job role'], ['industry', 'By industry'], ['time', 'Over time']].map(([k, l]) => <button key={k} className={`tab ${view === k ? 'on' : ''}`} onClick={() => setView(k)}>{l}</button>)}</div>}>
            {view !== 'time' ? (
              <>
                <select value={view === 'role' ? role : industry} onChange={(e) => (view === 'role' ? setRole(e.target.value) : setIndustry(e.target.value))} style={{ maxWidth: 280, marginBottom: 12 }} aria-label="Group">
                  {Object.keys(view === 'role' ? d.by_role : d.by_industry).map((k) => <option key={k}>{k}</option>)}
                </select>
                <div className="chart-box"><ResponsiveContainer>
                  <BarChart data={(view === 'role' ? d.by_role[role] : d.by_industry[industry]) || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" vertical={false} /><XAxis dataKey="skill" tick={{ fontSize: 10 }} interval={0} angle={-30} textAnchor="end" height={70} /><YAxis tick={{ fontSize: 11 }} unit="%" />
                    <Tooltip contentStyle={ChartTooltipStyle} formatter={(v, n, p) => [`${v}% (${p.payload.count} postings)`, 'Share of postings']} /><Bar dataKey="pct" fill="#38d9a9" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer></div>
              </>
            ) : (
              <>
                <div className="tabs" style={{ marginBottom: 12 }}>{d.top_skills.slice(0, 12).map((s) => (
                  <button key={s.skill} className={`tab ${trend.skills.includes(s.skill) ? 'on' : ''}`}
                    onClick={() => setPicked(trend.skills.includes(s.skill) ? trend.skills.filter((x) => x !== s.skill) : [...trend.skills, s.skill].slice(-6))}>{s.skill}</button>))}</div>
                <div className="chart-box"><ResponsiveContainer>
                  <LineChart data={trend.rows}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" /><XAxis dataKey="month" tick={{ fontSize: 11 }} interval={5} /><YAxis tick={{ fontSize: 11 }} />
                    <Tooltip contentStyle={ChartTooltipStyle} /><Legend wrapperStyle={{ fontSize: 12 }} />
                    {trend.skills.map((s, i) => <Line key={s} type="monotone" dataKey={s} stroke={CHART_COLORS[i % 6]} strokeWidth={2.5} dot={false} />)}
                  </LineChart>
                </ResponsiveContainer></div>
                <p className="tiny muted mt-sm">Postings per month that mention each skill.</p>
              </>
            )}
          </Card>

          {d.unmapped.length > 0 && (
            <Card className="mt" title="Terms found in the data but not in the dictionary" subtitle="Click one to add it as a new skill - counts update immediately">
              <div className="chips">{d.unmapped.slice(0, 12).map((u) => (
                <button key={u.token} className="prompt-btn" onClick={() => { setPrefill({ name: u.token.replace(/\b\w/g, (c) => c.toUpperCase()), aliases: u.token, category: 'Other' }); window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' }) }}>
                  + {u.token} <span className="muted">({u.count})</span></button>))}</div>
            </Card>
          )}
          <div className="mt"><DictionaryManager onChange={an.reload} prefill={prefill} setPrefill={setPrefill} /></div>
        </>
      )}</Async>
    </>
  )
}
