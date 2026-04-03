import { useEffect, useState } from 'react'
import { NavLink } from 'react-router-dom'
import { useTheme } from '../context/ThemeContext'

const NAV_LINKS = [
  { to: '/', label: 'Dashboard' },
  { to: '/live', label: 'Live Feeds' },
  { to: '/alerts', label: 'Alerts' },
  { to: '/staff', label: 'Staff' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/settings', label: 'Settings' },
]

export default function TopNav() {
  const { theme, toggleTheme } = useTheme()
  const [time, setTime] = useState(() => formatTime(new Date()))

  useEffect(() => {
    const id = setInterval(() => setTime(formatTime(new Date())), 60_000)
    return () => clearInterval(id)
  }, [])

  function formatTime(d: Date) {
    return d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: false })
  }

  return (
    <nav
      style={{
        height: 56,
        background: 'var(--bg-surface)',
        borderBottom: '1px solid var(--border-subtle)',
        backdropFilter: 'blur(12px)',
        display: 'flex',
        alignItems: 'center',
        padding: '0 20px',
        gap: 24,
        position: 'sticky',
        top: 0,
        zIndex: 100,
      }}
    >
      {/* Brand */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexShrink: 0 }}>
        <div
          style={{
            width: 28,
            height: 28,
            borderRadius: 8,
            background: 'var(--brand-gradient)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: 'var(--font-display)',
            fontSize: 14,
            fontWeight: 900,
            color: '#fff',
          }}
        >
          SV
        </div>
        <span
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: 15,
            fontWeight: 800,
            letterSpacing: '-0.02em',
            color: 'var(--text-primary)',
          }}
        >
          StoreVision
        </span>
      </div>

      {/* Nav Links */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 2, flex: 1, justifyContent: 'center' }}>
        {NAV_LINKS.map(({ to, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            style={({ isActive }) => ({
              fontFamily: 'var(--font-body)',
              fontSize: 12,
              fontWeight: 600,
              padding: '6px 14px',
              borderRadius: 8,
              textDecoration: 'none',
              color: isActive ? 'var(--text-primary)' : 'var(--text-tertiary)',
              background: isActive
                ? theme === 'dark'
                  ? 'rgba(255,255,255,0.08)'
                  : 'rgba(0,0,0,0.06)'
                : 'transparent',
              transition: 'color 0.15s, background 0.15s',
            })}
            onMouseEnter={e => {
              const el = e.currentTarget as HTMLAnchorElement
              if (!el.style.background || el.style.background === 'transparent') {
                el.style.color = 'var(--text-secondary)'
              }
            }}
            onMouseLeave={e => {
              const el = e.currentTarget as HTMLAnchorElement
              if (!el.classList.contains('active')) {
                el.style.color = ''
              }
            }}
          >
            {label}
          </NavLink>
        ))}
      </div>

      {/* Right Side */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexShrink: 0 }}>
        {/* Theme toggle */}
        <button
          onClick={toggleTheme}
          title="Toggle theme"
          style={{
            width: 28,
            height: 28,
            borderRadius: '50%',
            background: 'var(--bg-input)',
            border: '1px solid var(--border-default)',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 13,
            color: 'var(--text-secondary)',
          }}
        >
          {theme === 'dark' ? '☀' : '☾'}
        </button>

        {/* Store selector */}
        <select
          style={{
            background: 'var(--bg-input)',
            border: '1px solid var(--border-default)',
            borderRadius: 8,
            color: 'var(--text-secondary)',
            fontFamily: 'var(--font-body)',
            fontSize: 12,
            fontWeight: 500,
            padding: '4px 8px',
            cursor: 'pointer',
          }}
        >
          <option>All Stores (7) ▾</option>
          <option>KMF — Ameerpet</option>
          <option>KMF — Kothapet</option>
          <option>KMF — Boduppal</option>
          <option>KMF — AS Rao Nagar</option>
          <option>Mangalagowri — Nampally</option>
          <option>Mangalagowri — Shapur</option>
          <option>Mangalagowri — Musheerabad</option>
        </select>

        {/* Live indicator */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
          <style>{`
            @keyframes live-pulse {
              0%, 100% { opacity: 1; transform: scale(1); }
              50% { opacity: 0.5; transform: scale(1.3); }
            }
          `}</style>
          <div
            style={{
              width: 7,
              height: 7,
              borderRadius: '50%',
              background: 'var(--green)',
              animation: 'live-pulse 2s infinite',
            }}
          />
          <span
            style={{
              fontSize: 11,
              fontWeight: 600,
              color: 'var(--green)',
              fontFamily: 'var(--font-body)',
            }}
          >
            Live
          </span>
        </div>

        {/* Clock */}
        <span
          style={{
            fontFamily: 'var(--font-mono)',
            fontSize: 11,
            color: 'var(--text-tertiary)',
          }}
        >
          {time}
        </span>

        {/* Avatar */}
        <div
          style={{
            width: 28,
            height: 28,
            borderRadius: '50%',
            background: 'var(--brand-gradient)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: 'var(--font-display)',
            fontSize: 10,
            fontWeight: 800,
            color: '#fff',
            flexShrink: 0,
          }}
        >
          VS
        </div>
      </div>
    </nav>
  )
}
