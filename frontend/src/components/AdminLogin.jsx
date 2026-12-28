import { useEffect, useRef, useState } from 'react'
import { Lock } from 'lucide-react'
import { useApp } from '../context/AppContext'

// Asks for the admin password when an admin-only action (dataset upload, dictionary change) is attempted.
export default function AdminLogin() {
  const { loginOpen, adminLogin, cancelLogin } = useApp()
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const ref = useRef(null)

  useEffect(() => { if (loginOpen) { setPassword(''); setError(''); setTimeout(() => ref.current?.focus(), 100) } }, [loginOpen])
  if (!loginOpen) return null

  const submit = async (e) => {
    e?.preventDefault()
    if (!password) return
    setBusy(true); setError('')
    try { await adminLogin(password) } catch (err) { setError(err.message || 'Login failed.') } finally { setBusy(false) }
  }

  return (
    <div className="modal-back" role="dialog" aria-modal="true" aria-label="Admin login" onMouseDown={(e) => e.target === e.currentTarget && cancelLogin()}>
      <form className="modal" style={{ width: 'min(420px, 100%)' }} onSubmit={submit}>
        <div className="icon-box tone-purple" style={{ marginBottom: 12 }}><Lock size={22} /></div>
        <h2>Admin login</h2>
        <p className="muted small" style={{ margin: '6px 0 14px' }}>Uploading datasets and changing the skill dictionary is limited to the administrator. Enter the admin password (set in <code>backend/.env</code>).</p>
        <label className="field">Password
          <input ref={ref} type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" aria-label="Admin password" />
        </label>
        {error && <p role="alert" className="small" style={{ color: 'var(--on-red)', marginTop: 8 }}>{error}</p>}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8, marginTop: 18 }}>
          <button type="button" className="btn btn-outline" onClick={cancelLogin}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={busy || !password}>{busy ? 'Checking...' : 'Log in'}</button>
        </div>
      </form>
    </div>
  )
}
