import { Routes, Route } from 'react-router-dom'
import { AppProvider } from './context/AppContext'
import { ErrorBoundary } from './components/ErrorBoundary'
import { UploadPage } from './pages/UploadPage'
import { ResultsPage } from './pages/ResultsPage'
import { Header } from './components/Header'

export default function App() {
  return (
    <ErrorBoundary>
      <AppProvider>
        <Routes>
          <Route path="/" element={
            <div className="min-h-screen bg-bg-primary text-white">
              <div className="max-w-7xl mx-auto px-8">
                <Header />
                <UploadPage />
                <footer className="text-center py-8 mt-12 border-t border-gray-700 text-gray-400 text-sm">
                  Ultralytics YOLO + Temporal Convolution-Based Vision System for Airborne Threat Detection
                </footer>
              </div>
            </div>
          } />
          <Route path="/results/:jobId" element={<ResultsPage />} />
        </Routes>
      </AppProvider>
    </ErrorBoundary>
  )
}
