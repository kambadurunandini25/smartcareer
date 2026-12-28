import { useState } from 'react'
import { Plus, X } from 'lucide-react'
import { LEVELS } from '../data/staticOptions'

// Reusable editor for a list of { name, level } skills. Used on Skill Gap and Profile pages.
export default function SkillEditor({ skills, onChange, suggestions = [] }) {
  const [name, setName] = useState('')
  const [level, setLevel] = useState('Beginner')
  const listId = 'skill-suggestions'

  const add = (skillName = name, skillLevel = level) => {
    const clean = skillName.trim()
    if (!clean) return
    const exists = skills.some((s) => s.name.toLowerCase() === clean.toLowerCase())
    const next = exists
      ? skills.map((s) => (s.name.toLowerCase() === clean.toLowerCase() ? { ...s, level: skillLevel } : s))
      : [...skills, { name: clean, level: skillLevel }]
    onChange(next)
    setName('')
  }
  const setLevelAt = (i, lvl) => onChange(skills.map((s, idx) => (idx === i ? { ...s, level: lvl } : s)))
  const removeAt = (i) => onChange(skills.filter((_, idx) => idx !== i))

  return (
    <div className="skill-editor">
      <div className="skill-add">
        <input
          list={listId}
          value={name}
          placeholder="Type or choose a skill (e.g. Python)"
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), add())}
          aria-label="Skill name"
        />
        <datalist id={listId}>{suggestions.map((s) => <option key={s} value={s} />)}</datalist>
        <select value={level} onChange={(e) => setLevel(e.target.value)} aria-label="Proficiency level">
          {LEVELS.map((l) => <option key={l}>{l}</option>)}
        </select>
        <button type="button" className="btn btn-primary" onClick={() => add()}><Plus size={16} /> Add</button>
      </div>

      {skills.length === 0 ? (
        <p className="muted small">No skills added yet. Add your first skill above.</p>
      ) : (
        <ul className="skill-list">
          {skills.map((s, i) => (
            <li key={s.name}>
              <span className="skill-name">{s.name}</span>
              <select value={s.level} onChange={(e) => setLevelAt(i, e.target.value)} aria-label={`${s.name} level`}>
                {LEVELS.map((l) => <option key={l}>{l}</option>)}
              </select>
              <button type="button" className="icon-btn" onClick={() => removeAt(i)} aria-label={`Remove ${s.name}`}><X size={16} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
