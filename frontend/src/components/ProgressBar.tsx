import { WSProgressMessage } from '../types'

const STEPS = [
  { id: 'upload', label: 'Uploading' },
  { id: 'detecting', label: 'Ultralytics YOLO Detection' },
  { id: 'classifying', label: 'TCN Classification' },
  { id: 'encoding', label: 'Generating Output' },
  { id: 'done', label: 'Complete' },
]

interface ProgressBarProps {
  progress: WSProgressMessage | null
  uploadProgress: number
}

export function ProgressBar({ progress, uploadProgress }: ProgressBarProps) {
  const currentStep = progress?.step || 'upload'
  const pct = progress?.progress ?? uploadProgress
  const message = progress?.message || 'Preparing...'
  const stepIndex = STEPS.findIndex((s) => s.id === currentStep)

  return (
    <div className="mt-8 pt-8 border-t border-gray-700">
      <div className="text-center mb-6">
        <h3 className="text-xl font-semibold text-white">Processing Video</h3>
        <p className="text-gray-400 text-sm mt-1">{message}</p>
      </div>

      <div className="w-full h-2 bg-bg-secondary rounded-full overflow-hidden mb-8">
        <div
          className="h-full bg-gradient-to-r from-accent-primary to-accent-secondary transition-all duration-300"
          style={{ width: `${pct}%` }}
        />
      </div>

      <div className="grid grid-cols-5 gap-2">
        {STEPS.map((step, i) => (
          <div
            key={step.id}
            className={`
              flex flex-col items-center gap-2 p-3 rounded-lg transition-all duration-300
              ${i <= stepIndex
                ? 'opacity-100 bg-accent-primary/10 border border-accent-primary'
                : 'opacity-50 bg-bg-secondary'
              }
            `}
          >
            <div className={`
              w-10 h-10 rounded-full flex items-center justify-center font-semibold text-sm
              ${i <= stepIndex
                ? 'border-2 border-accent-primary bg-accent-primary text-bg-primary'
                : 'border-2 border-gray-700 bg-bg-card'
              }
            `}>
              {i + 1}
            </div>
            <span className="text-xs text-center text-gray-300">{step.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
