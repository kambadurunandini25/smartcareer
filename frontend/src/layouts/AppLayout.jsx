import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation, Link, Navigate } from 'react-router-dom'
import { BarChart3, BookOpenCheck, Database, FileText, Flame, LayoutDashboard, Lightbulb, LogOut, Map, Menu, Moon, Search, Sparkles, Sun, Target, TrendingUp, UserRound, Wand2, X } from 'lucide-react'
import { useApp } from '../context/AppContext'
import Onboarding from '../components/Onboarding'
import CommandPalette from '../components/CommandPalette'
import CounsellorWidget from '../components/CounsellorWidget'
import AdminLogin from '../components/AdminLogin'
import DashboardLogin from '../components/DashboardLogin'

// The sidebar follows the project workflow: data pipeline -> market insights -> student journey.
export const NAV_GROUPS = [
  { title: null, items: [{ to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard }] },
  { title: 'Data Pipeline', items: [
    { to: '/data', label: 'Job Data Collection', icon: Database },
    { to: '/cleaning', label: 'Data Cleaning', icon: Wand2 },
    { to: '/extraction', label: 'Skill Extraction', icon: Sparkles },
  ] },
  { title: 'Market Insights', items: [
    { to: '/trends', label: 'Job Market Trends', icon: BarChart3 },
    { to: '/demand-forecast', label: 'Job Demand Prediction', icon: TrendingUp },
    { to: '/skill-forecast', label: 'Skill Demand Prediction', icon: Flame },
  ] },
  { title: 'Student Journey', items: [
    { to: '/profile', label: 'Student Profile', icon: UserRound },
    { to: '/resume', label: 'Resume Scanner', icon: FileText },
    { to: '/skill-gap', label: 'Skill Gap Analysis', icon: Target },
    { to: '/recommendations', label: 'Skill Recommendations', icon: Lightbulb },
    { to: '/roadmap', label: 'Learning Roadmap', icon: Map },
  ] },
]
export const NAV = NAV_GROUPS.flatMap((g) => g.items)

export default function AppLayout() {
  const [open, setOpen] = useState(false)
  const [palette, setPalette] = useState(false)
  const { pathname } = useLocation()
  const { profile, theme, toggleTheme, onboarded, sessionRole, account, authLoading, logout } = useApp()
  const navGroups = sessionRole === 'admin'
    ? NAV_GROUPS.filter((group) => group.title !== 'Student Journey')
    : NAV_GROUPS.filter((group) => group.title !== 'Data Pipeline')
  const visibleNav = navGroups.flatMap((group) => group.items)

  useEffect(() => { setOpen(false); window.scrollTo(0, 0) }, [pathname])
  useEffect(() => {
    const onKey = (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); setPalette((p) => !p) } }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  if (authLoading) return <div className="auth-loading">Checking your sign-in...</div>
  if (!sessionRole) return pathname === '/dashboard' ? <DashboardLogin /> : <Navigate to="/dashboard" replace />
  if (sessionRole === 'student' && ['/data', '/cleaning', '/extraction'].includes(pathname)) {
    return <Navigate to="/dashboard" replace />
  }
  if (sessionRole === 'admin' && ['/profile', '/resume', '/skill-gap', '/recommendations', '/roadmap'].includes(pathname)) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <div className="app-shell">
      {open && <div className="overlay" onClick={() => setOpen(false)} />}
      <aside className={`sidebar ${open ? 'open' : ''}`}>
        <Link to="/" className="brand"><span className="brand-mark"><TrendingUp size={18} /></span> Smart Career</Link>
        <nav>
          {navGroups.map((g) => (
            <div key={g.title || 'top'}>
              {g.title && <p className="nav-title">{g.title}</p>}
              {g.items.map(({ to, label, icon: Icon }) => (
                <NavLink key={to} to={to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                  <Icon size={18} /> {label}
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        {sessionRole === 'student' && (
          <div className="sidebar-foot">
            <BookOpenCheck size={18} />
            <div>
              <p className="tiny muted">Target role</p>
              <p className="small"><strong>{profile.target_role}</strong></p>
            </div>
          </div>
        )}
      </aside>

      <div className="main-area">
        <header className="topbar">
          <button className="icon-btn menu-btn" onClick={() => setOpen((o) => !o)} aria-label="Toggle menu">
            {open ? <X size={22} /> : <Menu size={22} />}
          </button>
          <span className="topbar-title muted small">Prototype - job-market data is simulated sample data</span>
          <button className="search-btn" onClick={() => setPalette(true)} aria-label="Open command palette">
            <Search size={15} /> <span className="lbl">Quick search</span> <span className="kbd">Ctrl K</span>
          </button>
          <button className="icon-btn round" onClick={toggleTheme} aria-label="Toggle dark mode" title="Toggle dark mode">
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <span className="badge badge-purple topbar-role">{sessionRole === 'admin' ? 'Admin' : 'Student'}</span>
          {sessionRole === 'student' && <Link to="/profile" className="avatar" title="Profile">{(account?.name || profile.name || 'S').charAt(0).toUpperCase()}</Link>}
          <button className="icon-btn" onClick={logout} aria-label="Sign out" title="Sign out"><LogOut size={18} /></button>
        </header>
        <main className="content"><Outlet /></main>
      </div>
      {palette && <CommandPalette pages={visibleNav} onClose={() => setPalette(false)} />}
        {sessionRole === 'student' && <CounsellorWidget />}
      {sessionRole === 'admin' && <AdminLogin />}
      {sessionRole === 'student' && !onboarded && <Onboarding />}
    </div>
  )
}
