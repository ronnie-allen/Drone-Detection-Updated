import { createContext, useContext, useState, ReactNode } from 'react'
import { ProcessResponse } from '../types'

interface AppContextType {
  lastResult: ProcessResponse | null
  setLastResult: (r: ProcessResponse | null) => void
}

const AppContext = createContext<AppContextType | null>(null)

export function AppProvider({ children }: { children: ReactNode }) {
  const [lastResult, setLastResult] = useState<ProcessResponse | null>(null)
  return (
    <AppContext.Provider value={{ lastResult, setLastResult }}>
      {children}
    </AppContext.Provider>
  )
}

export function useAppContext() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useAppContext must be used within AppProvider')
  return ctx
}
