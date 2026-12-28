import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, CheckCircle2, FileUp, Info, Sparkles, X } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../context/AppContext'
import { LEVELS, SAMPLE_RESUME } from '../data/staticOptions'
import { Badge, Card, ErrorState, PageHeader, ProgressBar } from '../components/ui'

export default function Resume() {
  const { profile, updateProfile } = useApp()
  const [tab, setTab] = useState('file')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [drag, setDrag] = useState(false)
  const [result, setResult] = useState(null)   // { filename, words, skills[], suggested_roles[] }
  const [applied, setApplied] = useState(false)
  const fileRef = useRef(null)

  const run = async (promise) => {
    setBusy(true); setError(''); setApplied(false)
    try { setResult(await promise) } catch (e) { setError(e.message); setResult(null) } finally { setBusy(false) }
  }
  const onFile = (file) => file && run(api.parseResumeFile(file))
  const setLevel = (name, level) => setResult((r) => ({ ...r, skills: r.skills.map((s) => (s.name === name ? { ...s, level } : s)) }))
  const remove = (name) => setResult((r) => ({ ...r, skills: r.skills.filter((s) => s.name !== name) }))

  const apply = (replace) => {
    const incoming = result.skills.map((s) => ({ name: s.name, level: s.level }))
    const kept = replace ? [] : profile.skills.filter((p) => !incoming.some((i) => i.name.toLowerCase() === p.name.toLowerCase()))
    updateProfile({ skills: [...kept, ...incoming] })
    setApplied(true)
  }

  return (
    <>
      <PageHeader title="Resume Scanner" subtitle="Upload your resume and the NLP model extracts your skills automatically. Your file is processed in memory and never stored." />
      <div className="grid split">
        <Card title="1. Add your resume" subtitle="PDF, DOCX or TXT - up to 5 MB">
          <div className="tabs" style={{ marginBottom: 14 }}>
            <button className={`tab ${tab === 'file' ? 'on' : ''}`} onClick={() => setTab('file')}>Upload file</button>
            <button className={`tab ${tab === 'text' ? 'on' : ''}`} onClick={() => setTab('text')}>Paste text</button>
          </div>
          {tab === 'file' ? (
            <div className={`dropzone ${drag ? 'drag' : ''}`} onClick={() => fileRef.current?.click()}
              onDragOver={(e) => { e.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)}
              onDrop={(e) => { e.preventDefault(); setDrag(false); onFile(e.dataTransfer.files[0]) }}
              role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && fileRef.current?.click()}>
              <FileUp size={34} color="var(--purple)" />
              <strong>{busy ? 'Scanning your resume...' : 'Drop your resume here or click to browse'}</strong>
              <span className="muted small">Text-based PDFs work best (not scanned images)</span>
              <input ref={fileRef} type="file" accept=".pdf,.docx,.txt" hidden aria-label="Resume file" onChange={(e) => { onFile(e.target.files[0]); e.target.value = '' }} />
            </div>
          ) : (
            <>
              <textarea value={text} placeholder="Paste your resume text here..." onChange={(e) => setText(e.target.value)} aria-label="Resume text" />
              <button className="btn btn-primary mt-sm" disabled={busy || text.trim().length < 30} onClick={() => run(api.parseResumeText(text))}><Sparkles size={16} /> Scan text</button>
            </>
          )}
          <button className="btn btn-outline btn-sm mt-sm" disabled={busy} onClick={() => { setTab('text'); setText(SAMPLE_RESUME); run(api.parseResumeText(SAMPLE_RESUME)) }}>Try a sample resume</button>
          {error && <div className="banner mt-sm" role="alert"><Info size={18} /><span>{error}</span></div>}
        </Card>

        <div style={{ minWidth: 0 }}>
          {!result && !error && (
            <Card><div className="state-box"><Sparkles size={28} /><p><strong>Your extracted skills will appear here</strong></p><p className="muted small">The keyword matcher finds explicit skills; the ML model suggests related ones.</p></div></Card>
          )}
          {result && (
            <>
              <Card title={`2. Skills found in ${result.filename}`} subtitle={`${result.words} words scanned - ${result.skills.length} skills detected`}>
                <div className="banner" style={{ marginBottom: 14 }}><Info size={18} /><span>{result.note}</span></div>
                {result.skills.length === 0 && <p className="muted">No known skills were detected. Try adding a skills section to your resume.</p>}
                {result.skills.map((s) => (
                  <div className="skill-chip-row" key={s.name}>
                    <div><strong>{s.name}</strong><p className="tiny muted">{s.reason}</p></div>
                    <select value={s.level} onChange={(e) => setLevel(s.name, e.target.value)} aria-label={`${s.name} level`}>{LEVELS.map((l) => <option key={l}>{l}</option>)}</select>
                    <Badge tone={s.method === 'keyword' ? 'mint' : 'amber'}>{s.method === 'keyword' ? 'found in text' : `ML ${Math.round(s.confidence * 100)}%`}</Badge>
                    <button className="icon-btn" onClick={() => remove(s.name)} aria-label={`Remove ${s.name}`}><X size={16} /></button>
                  </div>
                ))}
                {result.skills.length > 0 && (
                  <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginTop: 16 }}>
                    <button className="btn btn-primary" onClick={() => apply(false)}><CheckCircle2 size={16} /> Add to my profile</button>
                    <button className="btn btn-outline" onClick={() => apply(true)}>Replace my skills</button>
                  </div>
                )}
                {applied && (
                  <div className="banner mt-sm" role="status" style={{ background: 'var(--mint-light)', color: 'var(--on-mint)' }}>
                    <CheckCircle2 size={18} /><span>Profile updated with {result.skills.length} skills. <Link to="/skill-gap" style={{ fontWeight: 700, textDecoration: 'underline' }}>See your skill gap analysis <ArrowRight size={12} style={{ verticalAlign: -1 }} /></Link></span>
                  </div>
                )}
              </Card>
              <Card className="mt-sm" title="Careers that fit this resume" subtitle="Predicted by the role classifier from your skills">
                {result.suggested_roles.map((r) => (
                  <div className="match-row" key={r.role}>
                    <div className="metric"><strong>{r.role}</strong><span className="muted small">{Math.round(r.probability * 100)}% confidence</span></div>
                    <ProgressBar value={r.probability * 100} tone="purple" label={`${r.role} confidence`} />
                    <button className="btn btn-outline btn-sm mt-sm" onClick={() => updateProfile({ target_role: r.role })} disabled={profile.target_role === r.role}>
                      {profile.target_role === r.role ? 'Current target role' : 'Set as target role'}
                    </button>
                  </div>
                ))}
              </Card>
            </>
          )}
        </div>
      </div>
    </>
  )
}
