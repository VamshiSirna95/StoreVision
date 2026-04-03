import { Routes, Route } from 'react-router-dom'
import { ThemeProvider } from './context/ThemeContext'
import TopNav from './components/TopNav'
import AmbientBackground from './components/AmbientBackground'
import Dashboard from './pages/Dashboard'
import LiveFeeds from './pages/LiveFeeds'
import Alerts from './pages/Alerts'
import Staff from './pages/Staff'
import Analytics from './pages/Analytics'
import Settings from './pages/Settings'

export default function App() {
  return (
    <ThemeProvider>
      <div style={{ minHeight: '100vh', background: 'var(--bg-base)', position: 'relative' }}>
        <AmbientBackground />
        <div style={{ position: 'relative', zIndex: 1 }}>
          <TopNav />
          <main>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/live" element={<LiveFeeds />} />
              <Route path="/alerts" element={<Alerts />} />
              <Route path="/staff" element={<Staff />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </div>
    </ThemeProvider>
  )
}
