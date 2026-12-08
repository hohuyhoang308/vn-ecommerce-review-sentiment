import { ArrowRight, CircleHelp, MessageSquareText, ScanLine, Sparkles } from 'lucide-react'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, integer, limits, type Label } from '../api'
import { ErrorMessage, PanelTitle, Sentiment, Spinner } from '../components/UI'
import { useJob } from '../components/useJob'

const examples = [
  { title: 'Khen sản phẩm', text: 'Đóng gói cẩn thận, hàng đúng mô tả.' },
  { title: 'Phàn nàn', text: 'Sản phẩm bị lỗi, shop không hỗ trợ đổi trả.' },
  { title: 'Khen chê lẫn nhau', text: 'Hàng ổn nhưng giao lâu quá.' },
]

export function SingleReview({ ready, modelName }: { ready: boolean; modelName?: string }) {
  const [text, setText] = useState('')
  const [validation, setValidation] = useState('')
  const job = useJob<{ label: Label }>()
  const input = useRef<HTMLTextAreaElement>(null)
  const output = useRef<HTMLElement>(null)
  useEffect(() => {
    const panel = output.current
    if (job.result && panel && !panel.closest('[hidden]') && panel.getBoundingClientRect().top > window.innerHeight - 84) {
      panel.scrollIntoView({ block: 'start' })
    }
  }, [job.result])
  const length = [...text].length
  const problem = validation || job.error

  function change(value: string) {
    job.reset()
    setValidation('')
    setText(value)
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!ready || job.busy) return
    if (!text.trim() || length > limits.characters) {
      setValidation(!text.trim() ? 'Cần nhập nội dung đánh giá.' : 'Đánh giá vượt giới hạn 5.000 ký tự.')
      input.current?.focus()
      return
    }
    setValidation('')
    void job.run((signal) => api.predict(text, signal))
  }

  return <>
    <div className="single-grid">
      <section className="panel input-panel">
        <PanelTitle icon={MessageSquareText} title="Nội dung đánh giá" description="Nhập đánh giá muốn phân tích hoặc thử một ví dụ." />
        <form onSubmit={submit}>
          <label htmlFor="review-text">Đánh giá của khách hàng</label>
          <textarea ref={input} id="review-text" rows={4} placeholder="Ví dụ: Sản phẩm đúng mô tả, đóng gói cẩn thận…"
            value={text} onChange={(event) => change(event.target.value)}
            aria-invalid={Boolean(validation) || length > limits.characters}
            aria-describedby={`review-length${problem ? ' review-error' : ''}`} />
          <div id="review-length" className={`field-meta ${length > limits.characters ? 'is-invalid' : ''}`}>{integer.format(length)} / 5.000 ký tự</div>
          {problem && <ErrorMessage id="review-error">{problem}</ErrorMessage>}
          <div className="form-actions">
            <button type="submit" className="button primary" disabled={!ready || job.busy}>
              {job.busy ? <Spinner /> : <Sparkles size={18} aria-hidden="true" />}{job.busy ? 'Đang phân tích…' : 'Phân tích đánh giá'}
              {!job.busy && <ArrowRight className="button-arrow" size={17} aria-hidden="true" />}
            </button>
            {text && <button type="button" className="button text-button" onClick={() => { change(''); input.current?.focus() }}>Xóa nội dung</button>}
          </div>
        </form>
        <div className="examples"><span>Thử ví dụ</span><div className="example-list">{examples.map((item) => (
          <button key={item.title} type="button" className="example" onClick={() => { change(item.text); input.current?.focus() }}>{item.title}</button>
        ))}</div></div>
      </section>
      <section className="panel result-panel" ref={output}>
        <PanelTitle icon={ScanLine} title="Kết quả phân tích" description="Nhãn cảm xúc mà mô hình dự đoán." />
        <div className={`result-body ${job.result ? job.result.label : ''}`} role="status" aria-atomic="true">
          {job.result ? <><Sentiment label={job.result.label} /><strong>{job.result.label === 'positive' ? 'Phản hồi tích cực' : 'Phản hồi tiêu cực'}</strong>
            <p>{modelName ?? 'Mô hình'} đã phân loại đánh giá này dựa trên nội dung bạn nhập.</p></> : <>
            <span className="result-illustration">{job.busy ? <Spinner /> : <ScanLine size={31} strokeWidth={1.55} aria-hidden="true" />}</span>
            <strong>{job.busy ? 'Đang đọc đánh giá' : 'Chưa có kết quả'}</strong>
            <p>{job.busy ? 'Vui lòng đợi trong giây lát.' : 'Nhập nội dung và bấm phân tích để xem kết quả tại đây.'}</p>
          </>}
        </div>
        <p className="result-foot"><CircleHelp size={17} aria-hidden="true" />Kết quả là nhãn dự đoán; không có điểm xác suất.</p>
      </section>
    </div>
    <aside className="notice"><CircleHelp size={21} aria-hidden="true" /><p><strong>Giới hạn của mô hình</strong> Mô hình chỉ có hai nhãn. Câu mỉa mai hoặc vừa khen vừa chê có thể bị phân loại sai.</p></aside>
  </>
}
