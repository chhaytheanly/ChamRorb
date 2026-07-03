import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from "react"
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

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    token: null,
    user: null,
    isAuthenticated: false,
    isLoading: true,
  })

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY)
    if (token) {
      try {
        const user = decodeJwt(token)
        setState({ token, user, isAuthenticated: true, isLoading: false })
      } catch {
        localStorage.removeItem(TOKEN_KEY)
        setState({ token: null, user: null, isAuthenticated: false, isLoading: false })
      }
    } else {
      setState((prev) => ({ ...prev, isLoading: false }))
    }
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const { token } = await loginApi(email, password)
    const user = decodeJwt(token)
    localStorage.setItem(TOKEN_KEY, token)
    setState({ token, user, isAuthenticated: true, isLoading: false })
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setState({ token: null, user: null, isAuthenticated: false, isLoading: false })
  }, [])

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
