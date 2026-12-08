import { ArrowDownToLine, ChevronLeft, ChevronRight, CircleHelp, FileSpreadsheet, ListFilter, Sparkles, UploadCloud } from 'lucide-react'
import { useRef, useState } from 'react'
import { api, integer, limits, type BatchResult } from '../api'
import { ErrorMessage, PanelTitle, Sentiment, Spinner } from '../components/UI'
import { useJob } from '../components/useJob'

const PAGE_SIZE = 10
const countLabels = { total: 'Tổng số dòng', positive: 'Tích cực', negative: 'Tiêu cực', errors: 'Dòng lỗi' } as const

type Filter = 'all' | 'positive' | 'negative' | 'error'

function BatchTable({ data, onExport, exporting, exportError }: { data: BatchResult; onExport: () => void; exporting: boolean; exportError: string }) {
  const [filter, setFilter] = useState<Filter>('all')
  const [page, setPage] = useState(1)
  const rows = data.rows.map((row, index) => ({ ...row, number: index + 1 }))
    .filter((row) => filter === 'all' || row.status === filter || row.predicted_label === filter)
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE))
  const showIds = data.rows.some((row) => row.review_id !== undefined)

  return <section className="panel batch-output">
    <div className="section-actions">
      <PanelTitle icon={ListFilter} title="Kết quả theo từng dòng" />
      <button type="button" className="button secondary" disabled={exporting} onClick={onExport}>
        {exporting ? <Spinner /> : <ArrowDownToLine size={17} aria-hidden="true" />}{exporting ? 'Đang xuất…' : 'Tải CSV kết quả'}
      </button>
    </div>
    {exportError && <ErrorMessage>{exportError}</ErrorMessage>}
    <div className="batch-counts" role="status" aria-atomic="true">{(Object.keys(countLabels) as (keyof typeof countLabels)[]).map((key) => (
      <div className={`batch-count ${key}`} key={key}><span>{countLabels[key]}</span><strong>{integer.format(data.summary[key])}</strong></div>
    ))}</div>
    <div className="table-filter"><label htmlFor="batch-filter">Hiển thị</label><select id="batch-filter" value={filter}
      onChange={(event) => { setFilter(event.target.value as Filter); setPage(1) }}>
      <option value="all">Tất cả</option><option value="positive">Tích cực</option><option value="negative">Tiêu cực</option><option value="error">Dòng lỗi</option>
    </select></div>
    <div className="table-scroll" role="region" aria-label="Bảng kết quả theo dòng" tabIndex={0}>
      <table className="data-table batch-table">
        <thead><tr><th scope="col">Dòng</th>{showIds && <th scope="col">ID đánh giá</th>}<th scope="col">Nội dung đánh giá</th><th scope="col">Kết quả</th></tr></thead>
        <tbody>{rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE).map((row) => (
          <tr key={row.number}><th scope="row">{row.number}</th>{showIds && <td>{row.review_id || '—'}</td>}
            <td className="review-cell">{row.text.length > 180 ? <details><summary>{row.text.slice(0, 160)}…</summary><p>{row.text}</p></details> : row.text || '—'}</td>
            <td>{row.predicted_label ? <Sentiment label={row.predicted_label} /> : <span className="row-error">{row.error_reason}</span>}</td>
          </tr>
        ))}{!rows.length && <tr><td colSpan={showIds ? 4 : 3}>Không có dòng nào khớp với bộ lọc.</td></tr>}</tbody>
      </table>
    </div>
    {pages > 1 && <div className="pagination">
      <button type="button" className="button secondary icon-button" aria-label="Trang trước" onClick={() => setPage(page - 1)} disabled={page === 1}><ChevronLeft size={19} aria-hidden="true" /></button>
      <span role="status">Trang {page} / {pages}</span>
      <button type="button" className="button secondary icon-button" aria-label="Trang sau" onClick={() => setPage(page + 1)} disabled={page === pages}><ChevronRight size={19} aria-hidden="true" /></button>
    </div>}
    <p className="meta-note">Các số đếm mô tả nhãn dự đoán của tệp, không đo độ chính xác.</p>
  </section>
}

export function BatchReviews({ ready }: { ready: boolean }) {
  const input = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [dragging, setDragging] = useState(false)
  const [validation, setValidation] = useState('')
  const job = useJob<BatchResult>()
  const download = useJob<void>()

  function select(next: File | null) {
    job.reset()
    download.reset()
    setValidation('')
    setFile(null)
    if (!next) return
    if (!next.name.toLowerCase().endsWith('.csv')) setValidation('Vui lòng chọn tệp có đuôi .csv.')
    else if (!next.size) setValidation('Tệp CSV rỗng.')
    else if (next.size > limits.csvBytes) setValidation('Tệp CSV vượt giới hạn 2 MB.')
    else setFile(next)
  }

  function exportFile() {
    if (!file) return
    void download.run(async (signal) => {
      const blob = await api.exportBatch(file, signal)
      if (signal.aborted) return
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'sentiment_results.csv'
      document.body.append(link)
      link.click()
      link.remove()
      window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    })
  }

  return <>
    <div className="batch-grid">
      <section className="panel upload-panel">
        <PanelTitle icon={FileSpreadsheet} title="Tệp đánh giá" description="Chọn tệp CSV chứa các đánh giá cần phân loại." />
        <input id="review-file" aria-label="Tệp CSV đánh giá" type="file" accept=".csv,text/csv" ref={input} hidden
          onChange={(event) => { select(event.target.files?.[0] ?? null); event.target.value = '' }} />
        <button className={`dropzone ${dragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`} type="button" onClick={() => input.current?.click()}
          onDragOver={(event) => { event.preventDefault(); setDragging(true) }} onDragLeave={() => setDragging(false)}
          onDrop={(event) => { event.preventDefault(); setDragging(false); select(event.dataTransfer.files[0] ?? null) }}>
          <span className="result-illustration">{file ? <FileSpreadsheet size={28} aria-hidden="true" /> : <UploadCloud size={28} aria-hidden="true" />}</span>
          <strong>{file ? file.name : 'Bấm để chọn hoặc kéo tệp vào đây'}</strong>
          <span>{file ? `${integer.format(Math.ceil(file.size / 1000))} KB · Bấm để đổi tệp` : 'Định dạng CSV · Tối đa 2 MB'}</span>
        </button>
        {(validation || job.error) && <ErrorMessage>{validation || job.error}</ErrorMessage>}
        <div className="form-actions">
          <button type="button" className="button primary" disabled={!file || !ready || job.busy || download.busy}
            onClick={() => { if (file) { download.reset(); void job.run((signal) => api.batch(file, signal)) } }}>
            {job.busy ? <Spinner /> : <Sparkles size={18} aria-hidden="true" />}{job.busy ? 'Đang phân tích…' : 'Phân tích CSV'}
          </button>
          {file && <button type="button" className="button text-button" onClick={() => select(null)}>Gỡ tệp</button>}
        </div>
      </section>
      <section className="panel format-panel">
        <PanelTitle icon={CircleHelp} title="Định dạng tệp" />
        <dl className="format-list">
          <div><dt>Cột bắt buộc</dt><dd><code>text</code></dd></div>
          <div><dt>Cột tùy chọn</dt><dd><code>review_id</code></dd></div>
          <div><dt>Mã hóa</dt><dd>UTF-8 hoặc UTF-8 BOM</dd></div>
          <div><dt>Giới hạn</dt><dd>2.000 dòng · 5.000 ký tự/dòng</dd></div>
        </dl>
        <a className="button secondary" href={api.sample} download><ArrowDownToLine size={17} aria-hidden="true" />Tải CSV mẫu</a>
      </section>
    </div>
    {job.result && <BatchTable data={job.result} onExport={exportFile} exportError={download.error} exporting={download.busy} />}
  </>
}
