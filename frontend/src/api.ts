export type Label = 'negative' | 'positive'

export const labels: Record<Label, string> = { negative: 'Tiêu cực', positive: 'Tích cực' }
export const limits = { characters: 5000, csvBytes: 2_000_000 } as const
export const integer = Intl.NumberFormat('vi-VN')
export const percent = Intl.NumberFormat('vi-VN', { style: 'percent', minimumFractionDigits: 2, maximumFractionDigits: 2 })
export const decimal = Intl.NumberFormat('vi-VN', { minimumFractionDigits: 4, maximumFractionDigits: 4 })

interface ModelInfo {
  name: string
  dataset: string
  train_sources: Record<string, number>
}

export interface Health {
  status: 'ready' | 'unavailable'
  model: ModelInfo | null
}

export interface BatchResult {
  summary: { total: number; positive: number; negative: number; errors: number }
  rows: { review_id?: string; text: string; predicted_label: Label | ''; status: 'ok' | 'error'; error_reason: string }[]
}

interface ModelScore {
  id: string
  name: string
  selected: boolean
  accuracy: number
  macro_f1: number
  recall_negative: number
}

export interface Evaluation {
  model: ModelInfo
  scores: ModelScore[]
  labels: [Label, Label]
  matrix: [[number, number], [number, number]]
  test_rows: number
}

async function request(path: string, { signal, ...init }: RequestInit = {}) {
  try {
    const timeout = AbortSignal.timeout(30_000)
    const response = await fetch(`/api${path}`, { ...init, signal: signal ? AbortSignal.any([signal, timeout]) : timeout })
    if (!response.ok) {
      const error = await response.json().catch(() => null)
      throw new Error(typeof error?.detail === 'string' ? error.detail : 'API chưa phản hồi. Vui lòng thử lại sau.')
    }
    return response
  } catch (error) {
    if (error instanceof DOMException && error.name === 'TimeoutError') {
      throw new Error('Yêu cầu quá thời gian chờ. Vui lòng thử lại.')
    }
    if (error instanceof TypeError) throw new Error('Không kết nối được API. Kiểm tra dịch vụ rồi thử lại.')
    throw error
  }
}

async function json<T>(path: string, init?: RequestInit): Promise<T> {
  return (await request(path, init)).json()
}

function csvBody(file: File, signal?: AbortSignal): RequestInit {
  return { method: 'POST', body: file, headers: { 'Content-Type': 'text/csv' }, signal }
}

export const api = {
  health: (signal?: AbortSignal) => json<Health>('/health', { signal }),
  evaluation: (signal?: AbortSignal) => json<Evaluation>('/evaluation', { signal }),
  predict: (text: string, signal: AbortSignal) => json<{ label: Label }>('/predict', {
    method: 'POST', body: JSON.stringify({ text }), headers: { 'Content-Type': 'application/json' }, signal,
  }),
  batch: (file: File, signal: AbortSignal) => json<BatchResult>('/predict/batch', csvBody(file, signal)),
  exportBatch: async (file: File, signal: AbortSignal) => (await request('/predict/batch?format=csv', csvBody(file, signal))).blob(),
  sample: '/api/sample.csv',
}

export function message(error: unknown): string {
  return error instanceof Error ? error.message : 'Đã xảy ra lỗi. Vui lòng thử lại.'
}
