import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Bot, CornerDownLeft, Moon, RotateCcw, Search } from 'lucide-react'
import { useApp } from '../context/AppContext'

// Ctrl/Cmd + K quick navigation. `pages` comes from the layout so the menu stays in one place.
export default function CommandPalette({ pages, onClose }) {
  const navigate = useNavigate()
  const { toggleTheme, setOnboarded, setChatOpen, sessionRole } = useApp()
  const [q, setQ] = useState('')
  const [active, setActive] = useState(0)
  const inputRef = useRef(null)

  const items = useMemo(() => {
    const all = [
      ...pages.map((p) => ({ label: p.label, icon: p.icon, run: () => navigate(p.to), group: 'Go to' })),
      ...(sessionRole === 'student' ? [{ label: 'Ask the Career Counsellor', icon: Bot, run: () => setChatOpen(true), group: 'Actions' }] : []),
      { label: 'Toggle dark / light mode', icon: Moon, run: toggleTheme, group: 'Actions' },
      ...(sessionRole === 'student' ? [{ label: 'Restart onboarding', icon: RotateCcw, run: () => setOnboarded(false), group: 'Actions' }] : []),
    ]
    return all.filter((i) => i.label.toLowerCase().includes(q.toLowerCase()))
  }, [q, pages, navigate, toggleTheme, setOnboarded, setChatOpen, sessionRole])

  useEffect(() => { inputRef.current?.focus() }, [])
  useEffect(() => setActive(0), [q])

  const choose = (item) => { item?.run(); onClose() }
  const onKey = (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setActive((a) => Math.min(a + 1, items.length - 1)) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive((a) => Math.max(a - 1, 0)) }
    else if (e.key === 'Enter') choose(items[active])
    else if (e.key === 'Escape') onClose()
  }

  return (
    <div className="modal-back" onMouseDown={(e) => e.target === e.currentTarget && onClose()} role="dialog" aria-label="Command palette">
      <div className="modal palette">
        <input ref={inputRef} value={q} onChange={(e) => setQ(e.target.value)} onKeyDown={onKey} placeholder="Search pages and actions..." aria-label="Search commands" />
        <ul>
          {items.length === 0 && <li style={{ cursor: 'default' }}><Search size={16} /> No results</li>}
          {items.map((it, i) => (
            <li key={it.label} className={i === active ? 'on' : ''} onMouseEnter={() => setActive(i)} onClick={() => choose(it)}>
              <it.icon size={16} /> <span style={{ flex: 1 }}>{it.label}</span>
              {i === active && <CornerDownLeft size={14} />}
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
