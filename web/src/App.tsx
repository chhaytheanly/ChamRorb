import { Navigate, Routes, Route } from "react-router-dom"
import { Layout } from "@/components/layout/Layout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import LoginPage from "@/pages/LoginPage"
import DashboardPage from "@/pages/DashboardPage"
import SessionsPage from "@/pages/SessionsPage"
import LiveMonitorPage from "@/pages/LiveMonitorPage"
import EventsPage from "@/pages/EventsPage"
import HealthPage from "@/pages/HealthPage"
import SettingsPage from "@/pages/SettingsPage"
import InventoryPage from "@/pages/InventoryPage"
import StockMovesPage from "@/pages/StockMovesPage"

function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/sessions" element={<SessionsPage />} />
          <Route path="/live" element={<LiveMonitorPage />} />
          <Route path="/events" element={<EventsPage />} />
          <Route path="/inventory" element={<InventoryPage />} />
          <Route path="/stock-moves" element={<StockMovesPage />} />
          <Route path="/health" element={<HealthPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
