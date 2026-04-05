interface ThreatTimelineProps {
  threatFrames: number
  totalFrames: number
}

export function ThreatTimeline({ threatFrames, totalFrames }: ThreatTimelineProps) {
  const threatPercentage = totalFrames > 0 ? (threatFrames / totalFrames) * 100 : 0

  return (
    <div className="mt-8 pt-8 border-t border-gray-700">
      <h3 className="text-lg font-semibold mb-4">Threat Distribution</h3>
      <div className="h-8 bg-bg-secondary rounded-lg overflow-hidden relative">
        <div className="flex h-full">
          <div
            className="bg-accent-danger transition-all duration-500"
            style={{ width: `${threatPercentage}%` }}
          />
          <div
            className="bg-accent-primary transition-all duration-500"
            style={{ width: `${100 - threatPercentage}%` }}
          />
        </div>
      </div>
      <div className="flex justify-between mt-2 text-xs text-gray-400">
        <span>Threat: {threatFrames} frames ({threatPercentage.toFixed(1)}%)</span>
        <span>Non-Threat: {totalFrames - threatFrames} frames ({(100 - threatPercentage).toFixed(1)}%)</span>
      </div>
      <div className="flex gap-8 justify-center mt-4">
        <div className="flex items-center gap-2 text-sm">
          <span className="w-5 h-5 rounded bg-accent-danger inline-block" />
          <span className="text-gray-300">Threat Detected</span>
        </div>
        <div className="flex items-center gap-2 text-sm">
          <span className="w-5 h-5 rounded bg-accent-primary inline-block" />
          <span className="text-gray-300">Non-Threat</span>
        </div>
      </div>
    </div>
  )
}
