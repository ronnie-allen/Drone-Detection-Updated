import { AlertTriangle, Shield, Target, BarChart3 } from 'lucide-react'
import { DetectionStats } from '../types'

interface StatsDashboardProps {
  stats: DetectionStats
}

export function StatsDashboard({ stats }: StatsDashboardProps) {
  const statCards = [
    {
      label: 'Threat Frames',
      value: stats.threat_frames.toString(),
      sub: `${stats.threat_percentage}% of video`,
      border: 'border-accent-danger',
      icon: <AlertTriangle className="w-8 h-8 text-accent-danger" />,
    },
    {
      label: 'Non-Threat Frames',
      value: stats.non_threat_frames.toString(),
      sub: 'Clear',
      border: 'border-accent-primary',
      icon: <Shield className="w-8 h-8 text-accent-primary" />,
    },
    {
      label: 'Total Detections',
      value: stats.total_detections.toString(),
      sub: `in ${stats.total_frames} frames`,
      border: 'border-accent-secondary',
      icon: <Target className="w-8 h-8 text-accent-secondary" />,
    },
    {
      label: 'Avg Confidence',
      value: `${(stats.avg_confidence * 100).toFixed(1)}%`,
      sub: 'Detection Accuracy',
      border: 'border-purple-500',
      icon: <BarChart3 className="w-8 h-8 text-purple-500" />,
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {statCards.map((card) => (
        <div
          key={card.label}
          className={`bg-bg-card p-6 rounded-xl border ${card.border} flex items-center gap-4 hover:-translate-y-1 hover:shadow-lg transition-all duration-300`}
        >
          {card.icon}
          <div>
            <h3 className="text-sm text-gray-400 mb-1">{card.label}</h3>
            <p className="text-3xl font-bold text-white leading-none">{card.value}</p>
            <p className="text-xs text-gray-400 mt-1">{card.sub}</p>
          </div>
        </div>
      ))}
    </div>
  )
}
