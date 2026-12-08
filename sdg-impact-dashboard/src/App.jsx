import { lazy, Suspense } from 'react'
import Dashboard from "./pages/Dashboard"
import { Navigate, Route, Routes } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'

const Projects = lazy(() => import('./pages/Projects'))
const MainContent = lazy(() => import('./components/MainContent'))
const ReportsPage = lazy(() => import('./pages/ReportsPage'))
const AddEntryPage = lazy(() => import('./pages/AddEntryPage'))
const Login = lazy(() => import('./pages/Login'))
const SDGAnalysis = lazy(() => import('./pages/SDGAnalysis'))

function App() {
  return (
    <Suspense fallback={<div className="p-6 text-center">Loading dashboard...</div>}>
      <Routes>
        <Route path="/login" element={<Login key="login" />} />
        <Route path="/signup" element={<Login key="signup" signup />} />
        <Route path="/" element={<Dashboard />}>
          <Route index element={<MainContent />} />
          <Route path="projects" element={<Projects />} />
          <Route path="benchmark" element={<Navigate to="/sdg-analysis" replace />} />
          <Route path="sdg-analysis" element={<SDGAnalysis />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="add-entry" element={<ProtectedRoute><AddEntryPage /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Suspense>
  )
}

export default App
