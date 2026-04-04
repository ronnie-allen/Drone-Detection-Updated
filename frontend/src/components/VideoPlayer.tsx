import { Download } from 'lucide-react'
import { useState, useEffect } from 'react'

interface VideoPlayerProps {
  filename: string
}

export function VideoPlayer({ filename }: VideoPlayerProps) {
  const [loaded, setLoaded] = useState(false)
  const [error, setError] = useState(false)
  const src = `/api/download/${filename}`

  useEffect(() => {
    setLoaded(false)
    setError(false)
  }, [filename])

  return (
    <div className="bg-bg-card p-8 rounded-2xl border border-gray-700 shadow-2xl">
      <h2 className="text-2xl font-semibold mb-6">Annotated Video Output</h2>
      <div className="relative w-full bg-bg-secondary rounded-lg overflow-hidden">
        <video
          key={filename}
          className="w-full block"
          controls
          onLoadedData={() => setLoaded(true)}
          onError={() => setError(true)}
        >
          <source src={src} />
          Your browser does not support the video tag.
        </video>
        {!loaded && !error && (
          <div className="absolute inset-0 bg-bg-primary/90 flex flex-col items-center justify-center gap-4">
            <div className="w-12 h-12 border-2 border-gray-700 border-t-accent-primary rounded-full animate-spin" />
            <p className="text-gray-400">Loading processed video...</p>
          </div>
        )}
        {error && (
          <div className="absolute inset-0 bg-bg-primary/90 flex flex-col items-center justify-center gap-4">
            <p className="text-accent-danger">Failed to load video</p>
          </div>
        )}
      </div>
      {loaded && (
        <div className="mt-6 flex justify-center">
          <a
            href={src}
            download={filename}
            className="flex items-center gap-2 px-8 py-3 bg-bg-secondary text-white border border-gray-700 rounded-lg hover:bg-accent-primary hover:text-bg-primary hover:border-accent-primary transition-all duration-300"
          >
            <Download className="w-5 h-5" />
            Download Video
          </a>
        </div>
      )}
    </div>
  )
}
