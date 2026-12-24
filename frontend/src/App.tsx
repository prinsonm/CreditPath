import { Route, Routes } from 'react-router'
import { Layout } from './components/Layout'
import { ActionPlanPage } from './routes/ActionPlanPage'
import { CoachPage } from './routes/CoachPage'
import { DashboardPage } from './routes/DashboardPage'
import { LoanSavingsPage } from './routes/LoanSavingsPage'
import { NotFoundPage } from './routes/NotFoundPage'
import { SimulatorPage } from './routes/SimulatorPage'

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<DashboardPage />} />
        <Route path="action-plan" element={<ActionPlanPage />} />
        <Route path="simulator" element={<SimulatorPage />} />
        <Route path="loan-savings" element={<LoanSavingsPage />} />
        <Route path="coach" element={<CoachPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
