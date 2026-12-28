import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { useLocalStorage } from '../hooks/useLocalStorage'
import { DEFAULT_PROFILE } from '../data/staticOptions'
import { adminToken, api, studentToken } from '../services/api'

// Shared state used by many pages: the student's profile, skill learning status, roadmap progress.
const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [storedProfile, setProfile] = useLocalStorage('sc_profile', DEFAULT_PROFILE)
  const profile = useMemo(() => ({ ...DEFAULT_PROFILE, ...storedProfile }), [storedProfile])   // fills fields added in newer versions
  const [rawStatus, setSkillStatus] = useLocalStorage('sc_skill_status', {})
  const skillStatus = useMemo(() => Object.fromEntries(Object.entries(rawStatus).map(([k, v]) => [k, v === 'Learning' ? 'In Progress' : v])), [rawStatus])
  const [doneTopics, setDoneTopics] = useLocalStorage('sc_done_topics', {})

  const [themePref, setThemePref] = useLocalStorage('sc_theme', null)
  const [onboarded, setOnboarded] = useLocalStorage('sc_onboarded', false)
  const theme = themePref || (window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
  useEffect(() => { document.documentElement.dataset.theme = theme }, [theme])
  const toggleTheme = useCallback(() => setThemePref(theme === 'dark' ? 'light' : 'dark'), [theme, setThemePref])

  // Career Counsellor chat window (floating agent icon)
  const [chatOpen, setChatOpen] = useState(false)
  const [pendingQuestion, setPendingQuestion] = useState(null)
  const askCounsellor = useCallback((q) => { setChatOpen(true); setPendingQuestion(q) }, [])

  // Admin login: actions that change the dataset or skill dictionary ask for the admin password when needed
  const [isAdmin, setIsAdmin] = useState(() => !!adminToken.get())
  const [loginOpen, setLoginOpen] = useState(false)
  const [sessionRole, setSessionRole] = useState(() => {
    try { return sessionStorage.getItem('sc_session_role') || (adminToken.get() ? 'admin' : studentToken.get() ? 'student' : null) } catch { return null }
  })
  const [account, setAccount] = useState(null)
  const [authLoading, setAuthLoading] = useState(() => !!sessionRole)
  useEffect(() => {
    let active = true
    const verifySession = async () => {
      if (!sessionRole) { setAuthLoading(false); return }
      try {
        if (sessionRole === 'admin') {
          const result = await api.adminMe()
          if (!result.admin) throw new Error('Admin session expired.')
          if (active) { setIsAdmin(true); setAccount({ role: 'admin', name: 'Administrator' }) }
        } else {
          const result = await api.studentMe()
          if (active) setAccount({ role: 'student', ...result.student })
        }
      } catch {
        if (active) {
          adminToken.clear()
          studentToken.clear()
          setIsAdmin(false)
          setAccount(null)
          setSessionRole(null)
          try { sessionStorage.removeItem('sc_session_role') } catch { /* storage may be blocked */ }
        }
      } finally {
        if (active) setAuthLoading(false)
      }
    }
    verifySession()
    return () => { active = false }
  }, [])
  const retry = useRef(null)
  const runAsAdmin = useCallback((fn) => new Promise((resolve, reject) => {
    const attempt = async () => {
      try { resolve(await fn()) }
      catch (e) {
        if (e.status === 401) { adminToken.clear(); setIsAdmin(false); retry.current = { attempt, reject }; setLoginOpen(true) }
        else reject(e)
      }
    }
    attempt()
  }), [])
  const adminLogin = useCallback(async (password) => {
    const res = await api.adminLogin(password)          // throws "Wrong password." on failure
    adminToken.set(res.token); setIsAdmin(true); setLoginOpen(false)
    const r = retry.current; retry.current = null
    if (r) r.attempt()
  }, [])
  const setRole = useCallback((role) => {
    setSessionRole(role)
    try { sessionStorage.setItem('sc_session_role', role) } catch { /* storage may be blocked */ }
  }, [])
  const loginAsAdmin = useCallback(async (password) => {
    await adminLogin(password)
    studentToken.clear()
    setAccount({ role: 'admin', name: 'Administrator' })
    setRole('admin')
  }, [adminLogin, setRole])
  const loginStudent = useCallback(async (email, password, register = false, name = '') => {
    const result = register
      ? await api.studentRegister(name, email, password)
      : await api.studentLogin(email, password)
    studentToken.set(result.token)
    adminToken.clear()
    setIsAdmin(false)
    setAccount({ role: 'student', ...result.student })
    setRole('student')
    return result.student
  }, [setRole])
  const logout = useCallback(() => {
    adminToken.clear()
    studentToken.clear()
    setIsAdmin(false)
    setAccount(null)
    setSessionRole(null)
    try { sessionStorage.removeItem('sc_session_role') } catch { /* storage may be blocked */ }
  }, [])
  const cancelLogin = useCallback(() => {
    setLoginOpen(false)
    retry.current?.reject(new Error('Admin login cancelled.'))
    retry.current = null
    if (sessionRole === 'admin' && !adminToken.get()) {
      setAccount(null)
      setSessionRole(null)
      try { sessionStorage.removeItem('sc_session_role') } catch { /* storage may be blocked */ }
    }
  }, [sessionRole])
  const updateProfile = useCallback((changes) => setProfile((p) => ({ ...p, ...changes })), [setProfile])
  const setStatus = useCallback((skill, status) => setSkillStatus((s) => ({ ...s, [skill]: status })), [setSkillStatus])
  const toggleTopic = useCallback((id) => setDoneTopics((d) => ({ ...d, [id]: !d[id] })), [setDoneTopics])

  const value = useMemo(
    () => ({ profile: sessionRole === 'admin' ? DEFAULT_PROFILE : profile, updateProfile, skillStatus: sessionRole === 'admin' ? {} : skillStatus, setStatus, doneTopics: sessionRole === 'admin' ? {} : doneTopics, toggleTopic, theme, toggleTheme, onboarded: sessionRole === 'admin' ? true : onboarded, setOnboarded, chatOpen: sessionRole === 'admin' ? false : chatOpen, setChatOpen, pendingQuestion: sessionRole === 'admin' ? null : pendingQuestion, setPendingQuestion, askCounsellor, isAdmin, runAsAdmin, loginOpen, adminLogin, loginAsAdmin, loginStudent, logout, sessionRole, account, authLoading, cancelLogin }),
    [profile, updateProfile, skillStatus, setStatus, doneTopics, toggleTopic, theme, toggleTheme, onboarded, setOnboarded, chatOpen, pendingQuestion, askCounsellor, isAdmin, runAsAdmin, loginOpen, adminLogin, loginAsAdmin, loginStudent, logout, sessionRole, account, authLoading, cancelLogin],
  )
  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export const useApp = () => useContext(AppContext)
