import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, ArrowRight, FileText, Rocket } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import { Badge, ScoreRing } from './ui'
import SkillEditor from './SkillEditor'

// First-visit wizard: name -> target role -> skills -> instant result.
export default function Onboarding() {
  const { profile, updateProfile, setOnboarded } = useApp()
  const navigate = useNavigate()
  const opts = useAsync(api.studentOptions, [])
  const [step, setStep] = useState(0)
  const [name, setName] = useState(profile.name === 'Student' ? '' : profile.name)
  const [role, setRole] = useState(profile.target_role)
  const [skills, setSkills] = useState([])  // start empty: the student tells us what they know
  const reqs = useAsync(() => api.studentGap({ target_role: role, skills: [], interests: [] }), [role])
  const roles = opts.data?.roles || []
  const required = (reqs.data?.requirements || []).slice(0, 8).map((r) => r.skill)
  const preview = useAsync(() => (step === 2 ? api.studentGap({ target_role: role, skills, interests: [] }) : Promise.resolve(null)), [step])

  const finish = (path = '/dashboard') => {
    updateProfile({ name: name.trim() || 'Student', target_role: role, skills })
    setOnboarded(true)
    navigate(path)
  }
  const skip = () => { setOnboarded(true) }
  const quickAdd = (s) => !skills.some((x) => x.name === s) && setSkills([...skills, { name: s, level: 'Beginner' }])

  return (
    <div className="modal-back" role="dialog" aria-modal="true" aria-label="Welcome to Smart Career">
      <div className="modal">
        <div className="dots">{[0, 1, 2].map((i) => <span key={i} className={i <= step ? 'on' : ''} />)}</div>

        {step === 0 && (
          <>
            <h2>Welcome to Smart Career</h2>
            <p className="muted small" style={{ margin: '6px 0 16px' }}>Let's set up your profile in under a minute. First, what should we call you and what career do you want?</p>
            <label className="field">Your name<input value={name} placeholder="e.g. Ravi" onChange={(e) => setName(e.target.value)} autoFocus /></label>
            <p className="small" style={{ marginTop: 16, fontWeight: 600 }}>Pick your target career</p>
            <div className="role-pick">
              {roles.map((r) => (
                <button key={r} className={`role-opt ${role === r ? 'on' : ''}`} onClick={() => setRole(r)}>{r}</button>
              ))}
            </div>
          </>
        )}

        {step === 1 && (
          <>
            <h2>What do you already know?</h2>
            <p className="muted small" style={{ margin: '6px 0 12px' }}>Tap the skills you have for <strong>{role}</strong>, then set your level. You can change this any time.</p>
            <div className="chips" style={{ marginBottom: 14 }}>
              {required.map((s) => (
                <button key={s} className="prompt-btn" onClick={() => quickAdd(s)} disabled={skills.some((x) => x.name === s)}>+ {s}</button>
              ))}
            </div>
            <SkillEditor skills={skills} onChange={setSkills} suggestions={opts.data?.skills || []} />
            <button className="btn btn-outline btn-sm mt-sm" onClick={() => { updateProfile({ name: name.trim() || 'Student', target_role: role }); setOnboarded(true); navigate('/resume') }}>
              <FileText size={14} /> Or upload my resume instead
            </button>
          </>
        )}

        {step === 2 && (
          <div style={{ textAlign: 'center' }}>
            <h2>You're all set{name ? `, ${name.trim()}` : ''}!</h2>
            <p className="muted small" style={{ margin: '6px 0 18px' }}>Here is your starting point for <strong>{role}</strong>.</p>
            {preview.data ? (
              <>
                <div style={{ display: 'grid', placeItems: 'center' }}><ScoreRing value={preview.data.readiness_score} size={170} label="career readiness" /></div>
                <div className="chips" style={{ justifyContent: 'center', marginTop: 16 }}>
                  <Badge tone="mint">{preview.data.skills_have.length} requirements met</Badge>
                  <Badge tone="amber">{preview.data.current_gaps.filter((g) => g.status === 'below').length} below level</Badge>
                  <Badge tone="red">{preview.data.current_gaps.filter((g) => g.status === 'missing').length} missing</Badge>
                </div>
              </>
            ) : <p className="muted">Calculating...</p>}
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 24, gap: 8, flexWrap: 'wrap' }}>
          <button className="btn btn-sm" style={{ background: 'transparent', color: 'var(--muted)' }} onClick={skip}>Skip for now</button>
          <div style={{ display: 'flex', gap: 8 }}>
            {step > 0 && <button className="btn btn-outline" onClick={() => setStep(step - 1)}><ArrowLeft size={16} /> Back</button>}
            {step < 2 && <button className="btn btn-primary" onClick={() => setStep(step + 1)}>Next <ArrowRight size={16} /></button>}
            {step === 2 && <>
              <button className="btn btn-outline" onClick={() => finish('/skill-gap')}>See full analysis</button>
              <button className="btn btn-primary" onClick={() => finish('/dashboard')}><Rocket size={16} /> Go to dashboard</button>
            </>}
          </div>
        </div>
      </div>
    </div>
  )
}
