import type { BatchResult } from './api'

const columns = ['text', 'predicted_label', 'status', 'error_reason'] as const

function csvField(value: string, literal: boolean): string {
  const text = literal && /^[\s\u001c-\u001f]*[=+@-]/u.test(value) ? `'${value}` : value
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text
}

export function resultCsv(rows: BatchResult['rows']): Blob {
  const fields = rows.some((row) => row.review_id !== undefined) ? ['review_id', ...columns] as const : columns
  const records = rows.map((row) => fields.map((field) =>
    csvField(row[field] ?? '', field === 'text' || field === 'review_id'),
  ).join(','))
  return new Blob(['\uFEFF', [fields.join(','), ...records, ''].join('\r\n')], { type: 'text/csv;charset=utf-8' })
}

export function downloadResults(rows: BatchResult['rows']) {
  const url = URL.createObjectURL(resultCsv(rows))
  const link = document.createElement('a')
  link.href = url
  link.download = 'sentiment_results.csv'
  document.body.append(link)
  link.click()
  link.remove()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}
