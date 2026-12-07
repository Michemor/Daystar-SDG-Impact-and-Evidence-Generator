import { lazy, Suspense } from 'react'
import Dashboard from "./pages/Dashboard"
import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'

const Projects = lazy(() => import('./pages/Projects'))
const MainContent = lazy(() => import('./components/MainContent'))
const ReportsPage = lazy(() => import('./pages/ReportsPage'))
const AddEntryPage = lazy(() => import('./pages/AddEntryPage'))
const Login = lazy(() => import('./pages/Login'))
const Benchmark = lazy(() => import('./pages/BenchMark'))
const SDGAnalysis = lazy(() => import('./pages/SDGAnalysis'))

function App() {
  return (
    <Suspense fallback={<div className="p-6 text-center">Loading dashboard...</div>}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        >
          <Route index element={<MainContent />} />
          <Route path="projects" element={<Projects />} />
          <Route path="benchmark" element={<Benchmark />} />
          <Route path="sdg-analysis" element={<SDGAnalysis />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="add-entry" element={<AddEntryPage />} />
        </Route>
      </Routes>
    </Suspense>
  )
}

export default App