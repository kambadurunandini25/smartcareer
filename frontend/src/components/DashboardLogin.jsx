import { useState } from 'react'
import { GraduationCap, LockKeyhole, TrendingUp } from 'lucide-react'
import { useApp } from '../context/AppContext'

export default function DashboardLogin() {
  const { loginAsAdmin, loginStudent, updateProfile, setOnboarded } = useApp()
  const [role, setRole] = useState('student')
  const [registering, setRegistering] = useState(false)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      if (role === 'admin') {
        await loginAsAdmin(password)
      } else {
        const student = await loginStudent(email, password, registering, name)
        updateProfile({ name: student.name })
        if (registering) setOnboarded(false)
      }
    } catch (err) {
      setError(err.message || 'Unable to sign in.')
    } finally {
      setBusy(false)
    }
  }

  const selectRole = (nextRole) => {
    setRole(nextRole)
    setRegistering(false)
    setPassword('')
    setError('')
  }

  return (
    <main className="login-page">
      <form className="card login-card" onSubmit={submit}>
        <div className="brand login-brand"><span className="brand-mark"><TrendingUp size={18} /></span> Smart Career</div>
        <h1>Sign in to your dashboard</h1>
        <p className="muted small">Choose your account type to continue.</p>

        <div className="login-roles" aria-label="Account type">
          <button type="button" aria-pressed={role === 'student'} className={`btn ${role === 'student' ? 'btn-primary' : 'btn-outline'}`} onClick={() => selectRole('student')}>
            <GraduationCap size={16} /> Student
          </button>
          <button type="button" aria-pressed={role === 'admin'} className={`btn ${role === 'admin' ? 'btn-primary' : 'btn-outline'}`} onClick={() => selectRole('admin')}>
            <LockKeyhole size={16} /> Admin
          </button>
        </div>

        {role === 'student' && (
          <div className="login-switch">
            <span>{registering ? 'Already have a student account?' : 'New to Smart Career?'}</span>
            <button type="button" className="text-btn" onClick={() => { setRegistering((value) => !value); setError('') }}>
              {registering ? 'Sign in' : 'Create account'}
            </button>
          </div>
        )}

        {role === 'student' && registering && (
          <label className="field">Full name
            <input value={name} onChange={(event) => setName(event.target.value)} autoComplete="name" required maxLength={100} />
          </label>
        )}
        {role === 'student' && (
          <label className="field">Email
            <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="email" required maxLength={254} />
          </label>
        )}
        <label className="field">{role === 'admin' ? 'Admin password' : 'Password'}
          <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete={role === 'student' && registering ? 'new-password' : 'current-password'} required minLength={role === 'student' && registering ? 8 : undefined} maxLength={200} />
        </label>
        {role === 'student' && registering && <p className="tiny muted">Password must be at least 8 characters.</p>}
        {role === 'admin' && <p className="tiny muted">Use the administrator password configured for this installation.</p>}
        {error && <p role="alert" className="small login-error">{error}</p>}
        <button type="submit" className="btn btn-primary login-submit" disabled={busy}>
          {busy ? 'Please wait...' : role === 'admin' ? 'Admin sign in' : registering ? 'Create student account' : 'Student sign in'}
        </button>
        <p className="tiny muted login-foot">Your sign-in session is kept for this browser tab.</p>
      </form>
    </main>
  )
}
