import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { useLocalStorage } from '../hooks/useLocalStorage'
import { DEFAULT_PROFILE } from '../data/staticOptions'
import { adminToken, api } from '../services/api'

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
  const cancelLogin = useCallback(() => { setLoginOpen(false); retry.current?.reject(new Error('Admin login cancelled.')); retry.current = null }, [])
  const adminLogout = useCallback(() => { adminToken.clear(); setIsAdmin(false) }, [])
  const openLogin = useCallback(() => setLoginOpen(true), [])

  const updateProfile = useCallback((changes) => setProfile((p) => ({ ...p, ...changes })), [setProfile])
  const setStatus = useCallback((skill, status) => setSkillStatus((s) => ({ ...s, [skill]: status })), [setSkillStatus])
  const toggleTopic = useCallback((id) => setDoneTopics((d) => ({ ...d, [id]: !d[id] })), [setDoneTopics])

  const value = useMemo(
    () => ({ profile, updateProfile, skillStatus, setStatus, doneTopics, toggleTopic, theme, toggleTheme, onboarded, setOnboarded, chatOpen, setChatOpen, pendingQuestion, setPendingQuestion, askCounsellor, isAdmin, runAsAdmin, loginOpen, adminLogin, cancelLogin, adminLogout, openLogin }),
    [profile, updateProfile, skillStatus, setStatus, doneTopics, toggleTopic, theme, toggleTheme, onboarded, setOnboarded, chatOpen, pendingQuestion, askCounsellor, isAdmin, runAsAdmin, loginOpen, adminLogin, cancelLogin, adminLogout, openLogin],
  )
  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export const useApp = () => useContext(AppContext)
