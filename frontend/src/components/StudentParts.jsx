import { Badge } from './ui'
import { STATUSES } from '../data/staticOptions'

export const PRIORITY_TONE = { High: 'red', Medium: 'amber', Low: 'blue' }
export const STATUS_TONE = { have: 'mint', below: 'amber', missing: 'red' }
export const STATUS_TEXT = { have: 'You have it', below: 'Below level', missing: 'Missing' }
export const PRIORITY_COLOR = { High: 'var(--on-red)', Medium: 'var(--on-amber)', Low: 'var(--on-blue)' }

export function PriorityBadge({ value }) { return value ? <Badge tone={PRIORITY_TONE[value]}>{value} priority</Badge> : null }

// Not Started / In Progress / Completed selector for one skill.
export function StatusToggle({ value, onChange }) {
  return (
    <div className="status-toggle" role="group" aria-label="Learning status">
      {STATUSES.map((s) => <button key={s} className={`${value === s ? 'on' : ''} ${s === 'Completed' ? 'done' : ''}`} onClick={() => onChange(s)}>{s}</button>)}
    </div>
  )
}

export function Growth({ v }) {
  if (v === null || v === undefined) return <span className="muted">n/a</span>
  return <span style={{ color: v >= 5 ? 'var(--on-mint)' : v <= -5 ? 'var(--on-red)' : 'var(--muted)', fontWeight: 700 }}>{v > 0 ? '+' : ''}{v}%</span>
}

export function GapTable({ rows, empty, showKind }) {
  if (!rows.length) return <p className="muted small">{empty}</p>
  return (
    <div className="table-wrap"><table>
      <thead><tr><th>Skill</th><th>Status</th><th>You / needed</th><th>In postings</th><th>Growth</th><th>Priority</th></tr></thead>
      <tbody>{rows.map((g) => (
        <tr key={g.skill}>
          <td><strong>{g.skill}</strong>{g.rising && showKind !== false && <> <Badge tone="mint">rising</Badge></>}</td>
          <td><Badge tone={STATUS_TONE[g.status]}>{STATUS_TEXT[g.status]}</Badge></td>
          <td className="small">{g.student_label} / {g.required_label}</td><td>{g.share_pct}%</td><td><Growth v={g.growth_pct} /></td>
          <td><PriorityBadge value={g.priority} /></td>
        </tr>
      ))}</tbody>
    </table></div>
  )
}
