import { useState, useCallback, useEffect } from 'react'
import { Upload, Brain, Zap, Loader2 } from 'lucide-react'
import { UploadZone } from '../components/UploadZone'
import { ProgressBar } from '../components/ProgressBar'
import { useVideoUpload } from '../hooks/useVideoUpload'
import { useWebSocket } from '../hooks/useWebSocket'
import { useNavigate } from 'react-router-dom'
import { useAppContext } from '../context/AppContext'

const FEATURES = [
  { icon: <Upload className="w-10 h-10 text-accent-primary" />, title: 'Real-Time Detection', desc: 'Ultralytics YOLO-powered object detection optimized for small airborne objects' },
  { icon: <Brain className="w-10 h-10 text-accent-primary" />, title: 'Temporal Analysis', desc: 'TCN-based threat classification with motion consistency learning' },
  { icon: <Zap className="w-10 h-10 text-accent-primary" />, title: 'High Performance', desc: '25-30 FPS processing with minimal false positives' },
]

export function UploadPage() {
  const navigate = useNavigate()
  const { setLastResult } = useAppContext()
  const { state, error, jobId, uploadProgress, upload, reset } = useVideoUpload()
  const { progress } = useWebSocket(state === 'uploading' ? jobId : null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  useEffect(() => {
    if (state === 'done' && jobId) {
      const timer = setTimeout(() => navigate(`/results/${jobId}`), 500)
      return () => clearTimeout(timer)
    }
  }, [state, jobId, navigate])

  const handleFileSelect = useCallback((file: File) => {
    setSelectedFile(file)
  }, [])

  const handleSubmit = useCallback(async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedFile) return

    try {
      const data = await upload(selectedFile)
      if (data) {
        setLastResult(data)
      }
    } catch {
      // error handled in hook
    }
  }, [selectedFile, upload, setLastResult])

  const handleReset = useCallback(() => {
    reset()
    setSelectedFile(null)
  }, [reset])

  const isProcessing = state === 'uploading'

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-bg-card rounded-2xl p-12 border border-gray-700 shadow-2xl">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold mb-2">Upload Surveillance Video</h2>
          <p className="text-gray-400">Drag and drop your video file or click to browse</p>
        </div>

        <form onSubmit={handleSubmit}>
          <UploadZone onFileSelect={handleFileSelect} disabled={isProcessing} />

          {selectedFile && (
            <button
              type="submit"
              disabled={isProcessing}
              className="w-full mt-6 py-4 bg-gradient-to-r from-accent-primary to-accent-secondary text-bg-primary font-semibold rounded-lg flex items-center justify-center gap-2 hover:shadow-lg hover:shadow-accent-primary/30 hover:-translate-y-0.5 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isProcessing ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>Processing...</span>
                </>
              ) : (
                <span>Process Video</span>
              )}
            </button>
          )}
        </form>

        {isProcessing && (
          <ProgressBar progress={progress} uploadProgress={uploadProgress} />
        )}

        {state === 'error' && error && (
          <div className="mt-6 p-4 bg-accent-danger/10 border border-accent-danger rounded-lg">
            <p className="text-accent-danger">{error}</p>
            <button onClick={handleReset} className="mt-2 text-sm text-gray-400 hover:text-white underline">
              Try again
            </button>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
        {FEATURES.map((f) => (
          <div key={f.title} className="bg-bg-card p-8 rounded-xl border border-gray-700 hover:border-accent-primary hover:-translate-y-1 transition-all duration-300">
            <div className="mb-4">{f.icon}</div>
            <h3 className="text-lg font-semibold mb-2">{f.title}</h3>
            <p className="text-sm text-gray-400">{f.desc}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
