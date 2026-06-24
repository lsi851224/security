import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { IS_DEV } from './services/config'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import Admin from './pages/Admin'
import Schedule from './pages/Schedule'
import MyPage from './pages/MyPage'
import Accounts from './pages/Accounts'
import MultiSelectDemo from './pages/MultiSelectDemo'
import ApplyRequest from './pages/ApplyRequest'
import Requests from './pages/Requests'

function ProtectedRoute({ children, adminOnly = false }) {
  const { isAuthenticated, isAdmin } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  if (adminOnly && !isAdmin) return <Navigate to="/" replace />
  return children
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      {IS_DEV && <Route path="/apply" element={<ApplyRequest />} />}
      <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      {IS_DEV && <Route path="/requests" element={<ProtectedRoute adminOnly><Requests /></ProtectedRoute>} />}
      <Route path="/admin" element={<ProtectedRoute adminOnly><Admin /></ProtectedRoute>} />
      <Route path="/schedule" element={<ProtectedRoute><Schedule /></ProtectedRoute>} />
      <Route path="/mypage" element={<ProtectedRoute><MyPage /></ProtectedRoute>} />
      <Route path="/accounts" element={<ProtectedRoute><Accounts /></ProtectedRoute>} />
      <Route path="/multi-select-demo" element={<ProtectedRoute><MultiSelectDemo /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
