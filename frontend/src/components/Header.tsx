import { Radar } from 'lucide-react'
import { Link, useLocation } from 'react-router-dom'

export function Header() {
  const location = useLocation()
  const isUploadPage = location.pathname === '/'

  return (
    <header className="flex justify-between items-center py-8 border-b border-gray-700 mb-12">
      <div className="flex items-center gap-4">
        <Radar className="w-10 h-10 text-accent-primary" />
        <div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-accent-primary to-accent-secondary bg-clip-text text-transparent">
            Airborne Threat Detection
          </h1>
          <p className="text-sm text-gray-400">Ultralytics YOLO + Temporal CNN Vision System</p>
        </div>
      </div>
      {!isUploadPage && (
        <Link
          to="/"
          className="px-6 py-3 bg-bg-card text-white rounded-lg border border-gray-700 hover:border-accent-primary hover:-translate-y-0.5 transition-all duration-300"
        >
          ← New Analysis
        </Link>
      )}
    </header>
  )
}
