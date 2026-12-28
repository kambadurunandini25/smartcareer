import { Link } from 'react-router-dom'
import { ArrowRight, GraduationCap, MessageCircle, Moon, Sun, Target, TrendingUp } from 'lucide-react'
import { useApp } from '../context/AppContext'
import { FEATURES, STEPS } from '../data/staticOptions'

const ICONS = { TrendingUp, Target, GraduationCap, MessageCircle }

export default function Landing() {
  const { theme, toggleTheme } = useApp()
  return (
    <div>
      <nav className="landing-nav">
        <span className="brand"><span className="brand-mark"><TrendingUp size={18} /></span> Smart Career</span>
        <div className="links">
          <a href="#how" className="hide-sm">How it works</a>
          <Link to="/trends" className="hide-sm">Job trends</Link>
          <button className="icon-btn round" onClick={toggleTheme} aria-label="Toggle dark mode">{theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}</button>
          <Link to="/dashboard" className="btn btn-primary btn-sm">Open app</Link>
        </div>
      </nav>

      <header className="hero">
        <div>
          <span className="badge badge-purple">AI-Based Job Trend Prediction and Skill Gap Development</span>
          <h1 style={{ marginTop: 16 }}>Build Your Future Career with <span>Data-Driven Insights</span></h1>
          <p className="lead">Discover emerging job opportunities, identify your skill gaps, and build a personalized roadmap to become career-ready.</p>
          <div className="hero-actions">
            <Link to="/trends" className="btn btn-primary btn-lg">Explore Career Insights <ArrowRight size={18} /></Link>
            <Link to="/dashboard" className="btn btn-outline btn-lg">Get Started</Link>
          </div>
        </div>
        <div className="hero-cards">
          {FEATURES.map((f) => {
            const Icon = ICONS[f.icon]
            return (
              <div key={f.title} className="card hover hero-card">
                <div className={`icon-box tone-${f.tone}`}><Icon size={22} /></div>
                <h3>{f.title}</h3>
                <p>{f.text}</p>
              </div>
            )
          })}
        </div>
      </header>

      <section className="section" id="how">
        <div className="section-title">
          <h2>How Smart Career works</h2>
          <p className="muted">Five simple steps from curiosity to career-ready.</p>
        </div>
        <div className="steps">
          {STEPS.map((s, i) => (
            <div key={s.title} className="card hover step">
              <div className="step-num">{i + 1}</div>
              <h3>Step {i + 1}: {s.title}</h3>
              <p>{s.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="cta">
        <h2>Ready to find your skill gaps?</h2>
        <p style={{ opacity: .9, marginTop: 8 }}>Start with the dashboard and build your plan in minutes.</p>
        <Link to="/skill-gap" className="btn btn-lg">Analyze my skills <ArrowRight size={18} /></Link>
      </section>
      <footer className="footer">Smart Career - student project prototype. All market data shown is simulated sample data.</footer>
    </div>
  )
}
