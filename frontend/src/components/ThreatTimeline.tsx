interface ThreatTimelineProps {
  threatFrames: number
  totalFrames: number
}

export function ThreatTimeline({ threatFrames, totalFrames }: ThreatTimelineProps) {
  const SEGMENTS = 100
  const threatRatio = threatFrames / Math.max(totalFrames, 1)
  const threatSegments = Math.round(threatRatio * SEGMENTS)

  return (
    <div className="mt-8 pt-8 border-t border-gray-700">
      <h3 className="text-lg font-semibold mb-4">Threat Timeline</h3>
      <div className="h-16 bg-bg-secondary rounded-lg overflow-hidden relative">
        <div className="flex h-full">
          {Array.from({ length: SEGMENTS }).map((_, i) => (
            <div
              key={i}
              className={`flex-1 transition-colors ${
                i < threatSegments ? 'bg-accent-danger' : 'bg-accent-primary'
              }`}
              style={{ opacity: 0.8 }}
            />
          ))}
        </div>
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
