import { AlertTriangle, Inbox } from 'lucide-react'
import { useCountUp } from '../hooks/useCountUp'

export function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="muted">{subtitle}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </div>
  )
}

export function Card({ title, subtitle, action, children, className = '' }) {
  return (
    <section className={`card ${className}`}>
      {(title || action) && (
        <div className="card-head">
          <div>
            {title && <h3>{title}</h3>}
            {subtitle && <p className="muted small">{subtitle}</p>}
          </div>
          {action}
        </div>
      )}
      {children}
    </section>
  )
}

// Animates the leading number of a value like "33%" or 12.
function AnimatedValue({ value }) {
  const m = typeof value === 'number' ? [null, String(value), ''] : typeof value === 'string' ? value.match(/^(\d+(?:\.\d+)?)(.*)$/) : null
  const n = useCountUp(m ? parseFloat(m[1]) : 0)
  if (!m) return value
  return <>{n.toFixed(m[1].includes('.') ? 1 : 0)}{m[2]}</>
}

export function StatCard({ icon: Icon, label, value, hint, tone = 'purple' }) {
  return (
    <div className="card stat-card">
      <div className={`icon-box tone-${tone}`}><Icon size={22} /></div>
      <div>
        <p className="muted small">{label}</p>
        <p className="stat-value"><AnimatedValue value={value} /></p>
        {hint && <p className="muted tiny">{hint}</p>}
      </div>
    </div>
  )
}

export function ProgressBar({ value, tone = 'purple', label }) {
  const pct = Math.max(0, Math.min(100, value))
  return (
    <div className="progress" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
      <div className={`progress-fill tone-bg-${tone}`} style={{ width: `${pct}%` }} />
    </div>
  )
}

export function Badge({ children, tone = 'purple' }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

export function Loading({ text = 'Loading...' }) {
  return (
    <div className="skeleton-wrap" role="status" aria-label={text}>
      <div className="skeleton sk-line" style={{ width: '40%' }} />
      <div className="skeleton sk-block" />
      <div className="skeleton sk-line" style={{ width: '70%' }} />
      <div className="skeleton sk-block" style={{ height: 100 }} />
    </div>
  )
}

// Circular score gauge (0-100) that animates when the value changes.
export function ScoreRing({ value, size = 150, stroke = 13, label, tone = '#6c5ce7' }) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r
  const pct = Math.max(0, Math.min(100, value))
  return (
    <div className="ring-wrap" style={{ width: size, height: size }}>
      <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--lavender-2)" strokeWidth={stroke} />
        <circle className="ring-fg" cx={size / 2} cy={size / 2} r={r} fill="none" stroke={tone} strokeWidth={stroke}
          strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * (1 - pct / 100)} />
      </svg>
      <div className="ring-text"><strong><AnimatedValue value={`${Math.round(pct)}%`} /></strong>{label && <span className="tiny muted">{label}</span>}</div>
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state-box error">
      <AlertTriangle size={26} />
      <p>{message}</p>
      {onRetry && <button className="btn btn-outline" onClick={onRetry}>Try again</button>}
    </div>
  )
}

export function EmptyState({ title, text }) {
  return (
    <div className="state-box">
      <Inbox size={26} />
      <p><strong>{title}</strong></p>
      {text && <p className="muted small">{text}</p>}
    </div>
  )
}

// Shows loading / error / content for the result of useAsync.
export function Async({ state, children, loadingText }) {
  if (state.error && !state.data) return <ErrorState message={state.error} onRetry={state.reload} />
  if (!state.data) return <Loading text={loadingText} />
  return children(state.data)
}

export const CHART_COLORS = ['#6c5ce7', '#4dabf7', '#38d9a9', '#a29bfe', '#f59fb5', '#ffc078']

export const ChartTooltipStyle = {
  borderRadius: 12, border: '1px solid var(--border)', boxShadow: 'var(--shadow-lg)', fontSize: 13, background: 'var(--surface)', color: 'var(--navy)',
}
