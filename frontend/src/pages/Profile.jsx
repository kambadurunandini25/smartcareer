import { useEffect, useState } from 'react'
import { Plus, Save, X } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Card, PageHeader } from '../components/ui'
import SkillEditor from '../components/SkillEditor'

export default function Profile() {
  const { profile, updateProfile, setOnboarded } = useApp()
  const opts = useAsync(api.studentOptions, [])
  const [draft, setDraft] = useState(profile)
  const [toast, setToast] = useState('')
  const [errors, setErrors] = useState({})
  const [proj, setProj] = useState({ title: '', description: '' })
  const set = (k) => (e) => setDraft((d) => ({ ...d, [k]: e.target.value }))
  const projects = draft.projects || []

  useEffect(() => { setDraft(profile) }, [profile])
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(''), 3000); return () => clearTimeout(t) }, [toast])

  const toggleArea = (a) => setDraft((d) => ({ ...d, interests: d.interests.includes(a) ? d.interests.filter((x) => x !== a) : [...d.interests, a] }))
  const addProject = () => { if (!proj.title.trim()) return; setDraft((d) => ({ ...d, projects: [...projects, { title: proj.title.trim(), description: proj.description.trim() }] })); setProj({ title: '', description: '' }) }

  const save = async () => {
    const e = {}
    if (!draft.name.trim()) e.name = 'Name is required'
    const year = Number(draft.graduation_year)
    if (!year || year < 2000 || year > 2040) e.graduation_year = 'Enter a year between 2000 and 2040'
    setErrors(e)
    if (Object.keys(e).length) return
    const clean = { ...draft, graduation_year: year }
    updateProfile(clean)
    try { await api.saveProfile(clean); setToast('Profile saved') } catch { setToast('Saved in this browser (backend not reachable)') }
  }

  const field = (label, key, props = {}) => (
    <label className="field">{label}<input value={draft[key] ?? ''} onChange={set(key)} {...props} />{errors[key] && <span className="tiny" style={{ color: 'var(--on-red)' }}>{errors[key]}</span>}</label>
  )

  return (
    <>
      <PageHeader title="Student Profile" subtitle="Module 7 - Your profile personalizes the skill gap analysis, recommendations, roadmap and career guidance." />
      <div className="grid grid-2" style={{ alignItems: 'start' }}>
        <div className="grid">
          <Card title="Personal and education">
            <div className="form-grid">
              {field('Name', 'name')}{field('College / education', 'college', { placeholder: 'Your college name' })}
              {field('Degree', 'degree')}{field('Branch', 'branch')}{field('Graduation year', 'graduation_year', { type: 'number' })}
              <label className="field">Target job role<select value={draft.target_role} onChange={set('target_role')}>{(opts.data?.roles || [draft.target_role]).map((r) => <option key={r}>{r}</option>)}</select></label>
            </div>
          </Card>
          <Card title="Preferred learning areas" subtitle="The Recommendation Agent favors skills from the areas you pick">
            <div className="chips">{(opts.data?.learning_areas || []).map((a) => (
              <button key={a} className={`tab ${draft.interests.includes(a) ? 'on' : ''}`} onClick={() => toggleArea(a)} aria-pressed={draft.interests.includes(a)}>{a}</button>
            ))}</div>
          </Card>
          <Card title="Projects and experience" subtitle="Add what you have built or worked on">
            {projects.map((p, i) => (
              <div key={p.title + i} className="skill-chip-row" style={{ gridTemplateColumns: '1fr auto' }}>
                <div><strong>{p.title}</strong>{p.description && <p className="tiny muted">{p.description}</p>}</div>
                <button className="icon-btn" onClick={() => setDraft((d) => ({ ...d, projects: projects.filter((_, x) => x !== i) }))} aria-label={`Remove ${p.title}`}><X size={16} /></button>
              </div>
            ))}
            <div className="form-grid">
              <label className="field">Project title<input value={proj.title} placeholder="e.g. Library management system" onChange={(e) => setProj({ ...proj, title: e.target.value })} /></label>
              <label className="field">Short description<input value={proj.description} placeholder="Tech used and what it does" onChange={(e) => setProj({ ...proj, description: e.target.value })} /></label>
            </div>
            <button className="btn btn-outline btn-sm mt-sm" onClick={addProject} disabled={!proj.title.trim()}><Plus size={14} /> Add project</button>
          </Card>
        </div>
        <Card title="Current skills and proficiency" subtitle="Add or remove skills and set your level (Beginner, Intermediate, Advanced)">
          <SkillEditor skills={draft.skills} onChange={(skills) => setDraft((d) => ({ ...d, skills }))} suggestions={opts.data?.skills || []} />
        </Card>
      </div>
      <div style={{ marginTop: 18, display: 'flex', gap: 10, flexWrap: 'wrap' }}>
        <button className="btn btn-primary btn-lg" onClick={save}><Save size={18} /> Save profile</button>
        <button className="btn btn-outline btn-lg" onClick={() => { setDraft(profile); setErrors({}) }}>Discard changes</button>
        <button className="btn btn-outline btn-lg" onClick={() => setOnboarded(false)}>Restart onboarding</button>
      </div>
      {toast && <div className="toast" role="status">{toast}</div>}
    </>
  )
}
