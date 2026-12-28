import { useMemo, useState } from 'react'
import { AlertTriangle, CheckCircle2, Columns3 } from 'lucide-react'
import { Badge } from './ui'

const ORDER = ['job_title', 'posting_date', 'job_description', 'required_skills', 'location', 'company', 'salary', 'experience', 'employment_type', 'industry']
const HINT = {
  job_title: 'Required', posting_date: 'Required - needed for trends and forecasts', job_description: 'Required: description or skills (at least one)',
  required_skills: 'Required: description or skills (at least one)', salary: 'Read as Indian rupees (LPA or full amounts). If your file uses dollars or another currency, choose "not in my file".',
}

// After choosing a CSV: match the file's columns to the standard fields before importing.
export default function MappingDialog({ info, onCancel, onImport }) {
  const [map, setMap] = useState(() => Object.fromEntries(ORDER.map((f) => [f, info.suggestion[f]?.column || ''])))
  const [tech, setTech] = useState(false)
  const samples = useMemo(() => Object.fromEntries(info.columns.map((c) => [c.name, c])), [info])

  const problems = []
  if (!map.job_title) problems.push('Choose the column that holds the job title.')
  if (!map.posting_date) problems.push('Choose the column that holds the posting date.')
  if (!map.job_description && !map.required_skills) problems.push('Choose a job description column or a required skills column (skills are extracted from them).')
  const used = Object.values(map).filter(Boolean)
  const dup = used.find((c, i) => used.indexOf(c) !== i)

  return (
    <div className="modal-back" role="dialog" aria-modal="true" aria-label="Match columns">
      <div className="modal" style={{ width: 'min(900px, 100%)' }}>
        <div className="icon-box tone-purple" style={{ marginBottom: 10 }}><Columns3 size={22} /></div>
        <h2>Match your columns to the standard fields</h2>
        <p className="muted small" style={{ margin: '6px 0 14px' }}>
          <strong>{info.filename}</strong>: {info.rows.toLocaleString()} rows, {info.columns.length} columns.
          {info.rows_in_file > info.rows && <> The file has {info.rows_in_file.toLocaleString()} rows; only the first {info.rows.toLocaleString()} will be used.</>} Check the detected columns and change any that are wrong.
        </p>
        <div className="table-wrap" style={{ maxHeight: '48vh', overflowY: 'auto' }}>
          <table>
            <thead><tr><th>Standard field</th><th>Column in your file</th><th>Example values</th></tr></thead>
            <tbody>{ORDER.map((f) => {
              const col = samples[map[f]]
              const how = info.suggestion[f]?.column === map[f] ? info.suggestion[f].match : null
              return (
                <tr key={f}>
                  <td style={{ minWidth: 190 }}><strong>{info.labels[f]}</strong>{['job_title', 'posting_date'].includes(f) && <span style={{ color: 'var(--on-red)' }}> *</span>}
                    {HINT[f] && <p className="tiny muted">{HINT[f]}</p>}</td>
                  <td style={{ minWidth: 220 }}>
                    <select value={map[f]} onChange={(e) => setMap({ ...map, [f]: e.target.value })} aria-label={`Column for ${info.labels[f]}`}>
                      <option value="">(not in my file)</option>{info.columns.map((c) => <option key={c.name} value={c.name}>{c.name}</option>)}
                    </select>
                    {how && <Badge tone={how === 'exact' ? 'mint' : 'amber'}>{how === 'exact' ? 'auto-detected' : 'best guess'}</Badge>}
                  </td>
                  <td className="small muted">{col ? (col.samples.length ? col.samples.map((v) => <div key={v} style={{ maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{v}</div>) : 'empty column') : '-'}{col && col.filled_pct < 50 && <div className="tiny" style={{ color: 'var(--on-amber)' }}>only {col.filled_pct}% filled</div>}</td>
                </tr>
              )
            })}</tbody>
          </table>
        </div>
        <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start', marginTop: 14, cursor: 'pointer' }}>
          <input type="checkbox" checked={tech} onChange={(e) => setTech(e.target.checked)} style={{ width: 18, height: 18, padding: 0, marginTop: 2, accentColor: 'var(--purple)' }} />
          <span className="small"><strong>Keep only tech postings</strong> - drops jobs that are not one of the tech roles (recommended for files with all kinds of jobs).</span>
        </label>
        {(problems.length > 0 || dup) && (
          <div className="banner mt-sm" role="alert" style={{ background: 'var(--red-light)', color: 'var(--on-red)' }}><AlertTriangle size={18} />
            <span>{problems.join(' ')}{dup && ` The column "${dup}" is used for more than one field.`}</span></div>
        )}
        {problems.length === 0 && !dup && <p className="small mt-sm" style={{ color: 'var(--on-mint)' }}><CheckCircle2 size={14} style={{ verticalAlign: -2 }} /> Ready to import. Cleaning and skill extraction will run next.</p>}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8, marginTop: 18 }}>
          <button className="btn btn-outline" onClick={onCancel}>Cancel</button>
          <button className="btn btn-primary" disabled={problems.length > 0 || !!dup} onClick={() => onImport(map, tech)}>Import dataset</button>
        </div>
      </div>
    </div>
  )
}
