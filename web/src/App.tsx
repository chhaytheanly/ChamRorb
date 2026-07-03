import { Routes, Route } from "react-router-dom"
import { Layout } from "@/components/layout/Layout"
import DashboardPage from "@/pages/DashboardPage"
import SessionsPage from "@/pages/SessionsPage"
import LiveMonitorPage from "@/pages/LiveMonitorPage"
import EventsPage from "@/pages/EventsPage"
import HealthPage from "@/pages/HealthPage"
import SettingsPage from "@/pages/SettingsPage"

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/sessions" element={<SessionsPage />} />
        <Route path="/live" element={<LiveMonitorPage />} />
        <Route path="/events" element={<EventsPage />} />
        <Route path="/health" element={<HealthPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Route>
    </Routes>
  )
}

export default App
