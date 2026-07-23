import { createContext, useContext, useState, useEffect, useCallback, useRef, type ReactNode } from "react"
import { loginApi, decodeJwt, type JwtPayload } from "@/services/auth"

interface AuthState {
  token: string | null
  user: JwtPayload | null
  isAuthenticated: boolean
  isLoading: boolean
}

interface AuthContextType extends AuthState {
  login: (email: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

const TOKEN_KEY = "pyfarm_auth_token"

function isTokenExpired(token: string): boolean {
  try {
    const payload = decodeJwt(token)
    if (!payload.exp) return false
    return Date.now() >= payload.exp * 1000
  } catch {
    return true
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    token: null,
    user: null,
    isAuthenticated: false,
    isLoading: true,
  })

  const logoutTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  const logout = useCallback(() => {
    if (logoutTimerRef.current) {
      clearTimeout(logoutTimerRef.current)
      logoutTimerRef.current = null
    }
    localStorage.removeItem(TOKEN_KEY)
    setState({ token: null, user: null, isAuthenticated: false, isLoading: false })
  }, [])

  const scheduleLogout = useCallback((token: string) => {
    if (logoutTimerRef.current) {
      clearTimeout(logoutTimerRef.current)
    }
    try {
      const { exp } = decodeJwt(token)
      if (!exp) return
      const msRemaining = exp * 1000 - Date.now()
      if (msRemaining <= 0) {
        logout()
        return
      }
      logoutTimerRef.current = setTimeout(() => {
        logout()
      }, msRemaining)
    } catch {
      // ignore decode errors here
    }
  }, [logout])

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY)
    if (token) {
      if (isTokenExpired(token)) {
        localStorage.removeItem(TOKEN_KEY)
        setState({ token: null, user: null, isAuthenticated: false, isLoading: false })
      } else {
        try {
          const user = decodeJwt(token)
          setState({ token, user, isAuthenticated: true, isLoading: false })
          scheduleLogout(token)
        } catch {
          localStorage.removeItem(TOKEN_KEY)
          setState({ token: null, user: null, isAuthenticated: false, isLoading: false })
        }
      }
    } else {
      setState((prev) => ({ ...prev, isLoading: false }))
    }

    return () => {
      if (logoutTimerRef.current) {
        clearTimeout(logoutTimerRef.current)
      }
    }
  }, [scheduleLogout])

  const login = useCallback(async (email: string, password: string) => {
    const { token } = await loginApi(email, password)
    const user = decodeJwt(token)
    localStorage.setItem(TOKEN_KEY, token)
    setState({ token, user, isAuthenticated: true, isLoading: false })
    scheduleLogout(token)
  }, [scheduleLogout])

  return (
    <AuthContext.Provider value={{ ...state, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider")
  return ctx
}
