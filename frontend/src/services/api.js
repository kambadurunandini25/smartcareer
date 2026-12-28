// All communication with the FastAPI backend lives here.
const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const TOKEN_KEY = 'sc_admin_token'
const STUDENT_TOKEN_KEY = 'sc_student_token'
export const adminToken = {
  get: () => { try { return sessionStorage.getItem(TOKEN_KEY) } catch { return null } },
  set: (t) => { try { sessionStorage.setItem(TOKEN_KEY, t) } catch { /* storage may be blocked */ } },
  clear: () => { try { sessionStorage.removeItem(TOKEN_KEY) } catch { /* ignore */ } },
}
export const studentToken = {
  get: () => { try { return sessionStorage.getItem(STUDENT_TOKEN_KEY) } catch { return null } },
  set: (t) => { try { sessionStorage.setItem(STUDENT_TOKEN_KEY, t) } catch { /* storage may be blocked */ } },
  clear: () => { try { sessionStorage.removeItem(STUDENT_TOKEN_KEY) } catch { /* ignore */ } },
}
const authHeader = () => (adminToken.get() ? { Authorization: 'Bearer ' + adminToken.get() } : {})

async function request(path, options = {}) {
  let res
  try {
    res = await fetch(BASE + path, {
      ...options,
      headers: { 'Content-Type': 'application/json', ...authHeader(), ...(options.headers || {}) },
    })
  } catch {
    throw new Error('Cannot reach the backend. Make sure it is running on http://localhost:8000')
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const body = await res.json()
      if (body.detail) message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch { /* ignore */ }
    const err = new Error(message)
    err.status = res.status   // lets the app react to 401 (admin login needed)
    throw err
  }
  return res.json()
}

async function upload(path, file, fields = {}) {
  const form = new FormData()
  form.append('file', file)
  Object.entries(fields).forEach(([k, v]) => form.append(k, v))
  let res
  try { res = await fetch(BASE + path, { method: 'POST', body: form, headers: authHeader() }) }
  catch { throw new Error('Cannot reach the backend. Make sure it is running on http://localhost:8000') }
  if (!res.ok) {
    let message = `Upload failed (${res.status})`
    try { const b = await res.json(); if (b.detail) message = b.detail } catch { /* ignore */ }
    const err = new Error(message)
    err.status = res.status
    throw err
  }
  return res.json()
}

const post = (path, body) => request(path, { method: 'POST', body: JSON.stringify(body) })
const studentPost = (path, body) => request(path, {
  method: 'POST',
  body: JSON.stringify(body),
  headers: { Authorization: 'Bearer ' + studentToken.get() },
})
const qs = (params = {}) => {
  const p = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => v && p.append(k, v))
  const s = p.toString()
  return s ? `?${s}` : ''
}

export const api = {
  studentOptions: () => request('/api/student/options'),
  studentGap: (profile) => post('/api/student/skill-gap', toPayload(profile)),
  studentRecs: (profile) => post('/api/student/recommendations', toPayload(profile)),
  studentRoadmap: (profile, hours) => post('/api/student/roadmap', { ...toPayload(profile), hours_per_week: hours }),
  careerPaths: (profile) => post('/api/student/career-paths', toPayload(profile)),
  counsellorChat: (message, profile, progress, context) => post('/api/counsellor/chat', { message, ...toPayload(profile), hours_per_week: 10, progress, context }),
  adminLogin: (password) => post('/api/auth/login', { password }),
  adminMe: () => request('/api/auth/me'),
  studentRegister: (name, email, password) => post('/api/auth/student/register', { name, email, password }),
  studentLogin: (email, password) => post('/api/auth/student/login', { email, password }),
  studentMe: () => request('/api/auth/student/me', { headers: { Authorization: 'Bearer ' + studentToken.get() } }),
  dataStatus: () => request('/api/data/status'),
  loadSample: () => post('/api/data/load-sample', {}),
  inspectDataset: (file) => upload('/api/data/inspect', file),
  uploadDataset: (file, mapping, techOnly = false) => (mapping ? upload('/api/data/upload', file, { mapping: JSON.stringify(mapping), tech_only: String(techOnly) }) : upload('/api/data/upload', file)),
  dataPreview: (stage) => request('/api/data/preview?stage=' + stage + '&limit=10'),
  cleaningReport: () => request('/api/data/cleaning-report'),
  getDictionary: () => request('/api/data/dictionary'),
  addSkill: (skill) => post('/api/data/dictionary', skill),
  deleteSkill: (name) => request('/api/data/dictionary/' + encodeURIComponent(name), { method: 'DELETE' }),
  extractText: (text) => post('/api/data/extract-text', { text }),
  skillAnalytics: () => request('/api/data/skill-analytics'),
  sampleCsvUrl: BASE + '/api/data/sample-csv',
  trendOverview: (filters) => request('/api/trends/overview' + qs(filters)),
  roleForecasts: () => request('/api/forecast/roles'),
  roleForecast: (role) => request('/api/forecast/roles/' + encodeURIComponent(role)),
  skillForecasts: () => request('/api/forecast/skills'),
  skillForecast: (skill) => request('/api/forecast/skills/' + encodeURIComponent(skill)),
  parseResumeText: (text) => post('/api/resume/parse-text', { text }),
  parseResumeFile: (file) => upload('/api/resume/parse', file),
  getProfile: () => request('/api/profile', { headers: { Authorization: 'Bearer ' + studentToken.get() } }),
  saveProfile: (profile) => studentPost('/api/profile', profile),
}

// The backend only needs the target role and skills from the profile.
function toPayload(profile) {
  return { target_role: profile.target_role, skills: profile.skills, interests: profile.interests || [], projects: profile.projects || [] }
}
