export interface DetectionStats {
  total_frames: number
  total_detections: number
  threat_frames: number
  non_threat_frames: number
  avg_confidence: number
  avg_threat_prob: number
  threat_percentage: number
  categories: Record<string, number>
}

export interface ProcessResponse {
  success: boolean
  job_id: string
  output_video: string
  stats: DetectionStats
}

export interface WSProgressMessage {
  job_id: string
  step: string
  progress: number
  message: string
  frame_count?: number
  total_frames?: number
}

export type UploadState = 'idle' | 'uploading' | 'processing' | 'done' | 'error'
