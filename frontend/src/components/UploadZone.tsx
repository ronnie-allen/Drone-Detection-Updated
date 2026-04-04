import { Upload, FileVideo, X } from 'lucide-react'
import { useState, useCallback, useRef } from 'react'

interface UploadZoneProps {
  onFileSelect: (file: File) => void
  disabled: boolean
}

const ALLOWED_EXTENSIONS = ['mp4', 'avi', 'mov']
const MAX_SIZE = 500 * 1024 * 1024

export function UploadZone({ onFileSelect, disabled }: UploadZoneProps) {
  const [dragOver, setDragOver] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const validateFile = useCallback((file: File): boolean => {
    const ext = file.name.split('.').pop()?.toLowerCase()
    if (!ext || !ALLOWED_EXTENSIONS.includes(ext)) {
      setErrorMsg(`Invalid format. Allowed: ${ALLOWED_EXTENSIONS.join(', ').toUpperCase()}`)
      return false
    }
    if (file.size > MAX_SIZE) {
      setErrorMsg('File too large. Maximum 500MB.')
      return false
    }
    setErrorMsg(null)
    return true
  }, [])

  const handleFile = useCallback((file: File) => {
    if (!validateFile(file)) return
    if (e?.dataTransfer?.files.length > 1) {
      setErrorMsg('Only one file at a time.')
      return
    }
    setSelectedFile(file)
    onFileSelect(file)
  }, [validateFile, onFileSelect])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }, [handleFile])

  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) handleFile(file)
  }, [handleFile])

  const handleRemove = useCallback(() => {
    setSelectedFile(null)
    setErrorMsg(null)
  }, [])

  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return `${Math.round((bytes / Math.pow(k, i)) * 100) / 100} ${sizes[i]}`
  }

  return (
    <div className="w-full">
      {!selectedFile ? (
        <div
          onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          onClick={() => !disabled && inputRef.current?.click()}
          className={`
            border-2 border-dashed rounded-xl p-12 text-center
            transition-all duration-300
            ${dragOver
              ? 'border-accent-primary bg-accent-primary/10 scale-[1.02]'
              : 'border-gray-700 bg-bg-secondary hover:border-accent-primary hover:bg-accent-primary/5'
            }
            ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
          `}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".mp4,.avi,.mov"
            onChange={handleInputChange}
            className="hidden"
            disabled={disabled}
          />
          <div className="flex flex-col items-center gap-4">
            <Upload className={`w-16 h-16 ${dragOver ? 'text-accent-primary' : 'text-gray-500'}`} />
            <div>
              <p className="text-lg font-medium text-white">Click to select or drag video here</p>
              <p className="text-sm text-gray-400 mt-1">
                Supported formats: MP4, AVI, MOV (Max 500MB)
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className="flex items-center justify-between bg-bg-secondary border border-gray-700 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <FileVideo className="w-6 h-6 text-accent-primary" />
            <div>
              <p className="font-semibold text-accent-primary">{selectedFile.name}</p>
              <p className="text-sm text-gray-400">{formatSize(selectedFile.size)}</p>
            </div>
          </div>
          <button
            onClick={handleRemove}
            className="text-accent-danger hover:scale-125 transition-transform p-1"
            type="button"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      )}

      {errorMsg && (
        <p className="mt-2 text-sm text-accent-danger">{errorMsg}</p>
      )}
    </div>
  )
}
