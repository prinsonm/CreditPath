import { Route, Routes } from 'react-router'
import { Layout } from './components/Layout'
import { NAV_ITEMS } from './routes/nav'
import { ComingSoonPage } from './routes/ComingSoonPage'
import { DashboardPage } from './routes/DashboardPage'
import { NotFoundPage } from './routes/NotFoundPage'

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<DashboardPage />} />
        {NAV_ITEMS.filter((item) => item.path !== '/').map((item) => (
          <Route
            key={item.path}
            path={item.path}
            element={<ComingSoonPage title={item.label} milestone={item.milestone} />}
          />
        ))}
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
