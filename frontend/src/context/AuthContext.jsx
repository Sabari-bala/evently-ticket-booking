import { useCallback, useEffect, useMemo, useState } from 'react'
import { AuthContext } from './auth-context'
import { api, setAccessToken } from '../services/api'

function decodeToken(token) {
  try {
    const payload = token.split('.')[1]
    const normalized = payload.replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(decodeURIComponent(
      atob(normalized).split('').map((char) =>
        `%${char.charCodeAt(0).toString(16).padStart(2, '0')}`,
      ).join(''),
    ))
  } catch {
    return null
  }
}

function getUser(token) {
  const payload = decodeToken(token)
  if (!payload?.user_id || !payload?.role) return null

  return {
    id: payload.user_id,
    name: payload.name,
    role: payload.role,
    email: payload.email,
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const saveSession = useCallback((data) => {
    setAccessToken(data.access)
    if (data.refresh) {
      sessionStorage.setItem('evently_refresh', data.refresh)
    }
    setUser(data.user || getUser(data.access))
  }, [])

  const logout = useCallback(() => {
    setAccessToken(null)
    sessionStorage.removeItem('evently_refresh')
    setUser(null)
  }, [])

  const login = useCallback(async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password })
    saveSession(data)
    return data
  }, [saveSession])

  const register = useCallback(async (name, email, password) => {
    const { data } = await api.post('/auth/register', { name, email, password })
    saveSession(data)
    return data
  }, [saveSession])

  useEffect(() => {
    let active = true

    async function restoreSession() {
      const refresh = sessionStorage.getItem('evently_refresh')

      if (!refresh) {
        setLoading(false)
        return
      }

      try {
        const { data } = await api.post('/auth/refresh', { refresh })
        if (active) {
          setAccessToken(data.access)
          setUser(getUser(data.access))
        }
      } catch {
        if (active) logout()
      } finally {
        if (active) setLoading(false)
      }
    }

    restoreSession()

    const handleExpired = () => logout()
    window.addEventListener('evently:session-expired', handleExpired)

    return () => {
      active = false
      window.removeEventListener('evently:session-expired', handleExpired)
    }
  }, [logout])

  const value = useMemo(
    () => ({ user, loading, login, register, logout }),
    [user, loading, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
