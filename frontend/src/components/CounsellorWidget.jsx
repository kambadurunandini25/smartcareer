import { useCallback, useEffect, useRef, useState } from 'react'
import { Bot, Database, Info, Send, Sparkles, Trash2, X } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../context/AppContext'
import Rich from './Rich'

const STARTERS = ['What are my biggest skill gaps?', 'What should I learn first?', 'Create a learning plan for me', 'Which skills are trending?', 'Which career suits my skills?', 'How can I prepare for interviews?']
const BASIS = {
  dataset: { icon: Database, text: 'Based on the project dataset' },
  mixed: { icon: Info, text: 'General guidance, tailored with dataset skills' },
  general: { icon: Info, text: 'General guidance - not from the dataset' },
}

// The Career Counsellor Agent as a floating icon + chat window available on every page.
export default function CounsellorWidget() {
  const { profile, skillStatus, chatOpen, setChatOpen, pendingQuestion, setPendingQuestion } = useApp()
  const greeting = { role: 'bot', text: `Hi ${profile.name && profile.name !== 'Student' ? profile.name : 'there'}! I'm your **Career Counsellor Agent**. Ask me about your skill gaps, what to learn, your roadmap, job and skill trends, salaries, interviews - I answer from your profile and the project's job dataset, and I tell you when an answer is general advice.` }
  const [messages, setMessages] = useState([greeting])
  const [suggestions, setSuggestions] = useState(STARTERS)
  const [ctx, setCtx] = useState({})
  const [input, setInput] = useState('')
  const [typing, setTyping] = useState(false)
  const endRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [messages, typing, chatOpen])
  useEffect(() => { if (chatOpen) setTimeout(() => inputRef.current?.focus(), 150) }, [chatOpen])
  useEffect(() => {
    if (!chatOpen) return
    const onKey = (e) => e.key === 'Escape' && setChatOpen(false)
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [chatOpen, setChatOpen])

  const send = useCallback(async (text) => {
    const msg = (text ?? input).trim()
    if (!msg || typing) return
    setInput(''); setSuggestions([])
    setMessages((m) => [...m, { role: 'user', text: msg }])
    setTyping(true)
    try {
      const [res] = await Promise.all([api.counsellorChat(msg, profile, skillStatus, ctx), new Promise((r) => setTimeout(r, 650))])
      setMessages((m) => [...m, { role: 'bot', text: res.reply, basis: res.basis, sources: res.sources }])
      setCtx(res.context || {}); setSuggestions(res.suggestions || [])
    } catch (e) {
      setMessages((m) => [...m, { role: 'bot', text: `Sorry, I could not answer that: ${e.message}`, basis: 'general', sources: [] }])
      setSuggestions(STARTERS)
    } finally { setTyping(false) }
  }, [input, typing, profile, skillStatus, ctx])

  // a page asked a question on the student's behalf ("Ask the Counsellor" buttons)
  useEffect(() => { if (pendingQuestion && chatOpen) { const q = pendingQuestion; setPendingQuestion(null); send(q) } }, [pendingQuestion, chatOpen, send, setPendingQuestion])

  const clear = () => { setMessages([greeting]); setCtx({}); setSuggestions(STARTERS) }
  const extra = (m) => (m.basis !== 'general' ? (m.sources || []).filter((x) => x !== 'General guidance') : [])

  return (
    <>
      {!chatOpen && (
        <button className="cc-fab" onClick={() => setChatOpen(true)} aria-label="Open Career Counsellor chat" title="Ask the Career Counsellor">
          <Bot size={26} /><Sparkles size={13} className="cc-spark" /><span className="cc-fab-label">Career Counsellor</span>
        </button>
      )}
      {chatOpen && (
        <section className="cc-panel" role="dialog" aria-label="Career Counsellor Agent">
          <header className="cc-head">
            <span className="cc-avatar"><Bot size={20} /></span>
            <div style={{ flex: 1, minWidth: 0 }}><strong>Career Counsellor</strong><p className="tiny">Agent - uses your profile and the job dataset</p></div>
            <button className="cc-icon" onClick={clear} aria-label="Clear conversation" title="Clear conversation"><Trash2 size={16} /></button>
            <button className="cc-icon" onClick={() => setChatOpen(false)} aria-label="Close chat"><X size={18} /></button>
          </header>
          <div className="cc-log" aria-live="polite">
            {messages.map((m, i) => (
              <div key={i} className={`cc-msg ${m.role}`}>
                {m.role === 'bot' ? <Rich text={m.text} /> : m.text}
                {m.role === 'bot' && m.basis && (() => { const B = BASIS[m.basis]; return (
                  <div className={`cc-basis ${m.basis}`}><B.icon size={12} /><span>{B.text}{extra(m).length ? ` - ${extra(m).join(', ')}` : ''}</span></div>) })()}
              </div>
            ))}
            {typing && <div className="cc-msg bot" aria-label="Typing"><div className="typing"><span /><span /><span /></div></div>}
            <div ref={endRef} />
          </div>
          {suggestions.length > 0 && !typing && (
            <div className="cc-chips">{suggestions.map((s) => <button key={s} className="prompt-btn" onClick={() => send(s)}>{s}</button>)}</div>
          )}
          <div className="cc-input">
            <input ref={inputRef} value={input} placeholder="Ask a career question..." onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && send()} aria-label="Message to the Career Counsellor" maxLength={500} />
            <button className="btn btn-primary" onClick={() => send()} disabled={!input.trim() || typing} aria-label="Send"><Send size={16} /></button>
          </div>
          <p className="cc-note">Prototype: rule-based agent, not an AI language model.</p>
        </section>
      )}
    </>
  )
}
