import { createContext, useContext, useState, useCallback } from 'react'
import { isAuthenticated, getCurrentUsername, isAdmin, getUserGroups, logout as doLogout } from '../services/auth'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [, setTick] = useState(0)
  const refresh = useCallback(() => setTick(t => t + 1), [])

  const value = {
    isAuthenticated: isAuthenticated(),
    username: getCurrentUsername(),
    isAdmin: isAdmin(),
    groups: getUserGroups(),
    logout: doLogout,
    refresh,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
