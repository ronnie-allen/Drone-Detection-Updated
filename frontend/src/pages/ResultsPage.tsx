import { useParams, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { Header } from '../components/Header'
import { VideoPlayer } from '../components/VideoPlayer'
import { StatsDashboard } from '../components/StatsDashboard'
import { CategoryBreakdown } from '../components/CategoryBreakdown'
import { ThreatTimeline } from '../components/ThreatTimeline'
import { useAppContext } from '../context/AppContext'
import { ProcessResponse } from '../types'

export function ResultsPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const { lastResult } = useAppContext()
  const [result, setResult] = useState<ProcessResponse | null>(null)

  useEffect(() => {
    if (lastResult && lastResult.job_id === jobId) {
      setResult(lastResult)
    } else {
      const stored = localStorage.getItem(`result_${jobId}`)
      if (stored) {
        setResult(JSON.parse(stored))
      } else {
        navigate('/')
      }
    }
  }, [jobId, lastResult, navigate])

  if (!result) {
    return (
      <div className="min-h-screen bg-bg-primary text-white">
        <div className="max-w-7xl mx-auto px-8">
          <Header />
          <div className="flex items-center justify-center py-20">
            <p className="text-gray-400">No results available. Please upload a video.</p>
          </div>
        </div>
      </div>
    )
  }

  useEffect(() => {
    if (result) {
      localStorage.setItem(`result_${result.job_id}`, JSON.stringify(result))
    }
  }, [result])

  return (
    <div className="min-h-screen bg-bg-primary text-white">
      <div className="max-w-7xl mx-auto px-8">
        <Header />
        <div className="grid gap-8">
          <VideoPlayer filename={result.output_video} />
          <StatsDashboard stats={result.stats} />
          <div className="bg-bg-card p-8 rounded-2xl border border-gray-700">
            <h2 className="text-2xl font-semibold mb-6">Analysis Summary</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="flex justify-between p-4 bg-bg-secondary rounded-lg">
                <span className="text-gray-400">Total Frames:</span>
                <span className="font-semibold text-accent-primary">{result.stats.total_frames}</span>
              </div>
              <div className="flex justify-between p-4 bg-bg-secondary rounded-lg">
                <span className="text-gray-400">Objects Detected:</span>
                <span className="font-semibold text-accent-primary">{result.stats.total_detections}</span>
              </div>
              <div className="flex justify-between p-4 bg-bg-secondary rounded-lg">
                <span className="text-gray-400">Threat Probability:</span>
                <span className="font-semibold text-accent-primary">{(result.stats.avg_threat_prob * 100).toFixed(1)}%</span>
              </div>
              <div className="flex justify-between p-4 bg-bg-secondary rounded-lg">
                <span className="text-gray-400">Avg Confidence:</span>
                <span className="font-semibold text-accent-primary">{(result.stats.avg_confidence * 100).toFixed(1)}%</span>
              </div>
            </div>
            <CategoryBreakdown categories={result.stats.categories} />
            <ThreatTimeline threatFrames={result.stats.threat_frames} totalFrames={result.stats.total_frames} />
          </div>
        </div>
        <footer className="text-center py-8 mt-12 border-t border-gray-700 text-gray-400 text-sm">
          YOLOv10 + Temporal Convolution-Based Vision System for Airborne Threat Detection
        </footer>
      </div>
    </div>
  )
}
