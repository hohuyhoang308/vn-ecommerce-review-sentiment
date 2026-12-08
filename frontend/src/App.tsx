import { Activity, BarChart3, ChevronRight, CircleHelp, FileSpreadsheet, MessageSquareText, RefreshCw } from 'lucide-react'
import { useEffect, useState, type MouseEvent } from 'react'
import { api, message, type Evaluation, type Health } from './api'
import { Hero, type View } from './components/Hero'
import { SingleReview } from './features/SingleReview'
import { BatchReviews } from './features/BatchReviews'
import { ModelEvaluation } from './features/ModelEvaluation'

const views = {
  'phan-tich': { title: 'Phân tích đánh giá', icon: MessageSquareText },
  'csv': { title: 'Phân tích CSV', icon: FileSpreadsheet },
  'mo-hinh': { title: 'Đánh giá mô hình', icon: BarChart3 },
} as const

function viewFromHash(): View {
  const hash = window.location.hash.slice(1)
  return Object.hasOwn(views, hash) ? hash as View : 'phan-tich'
}

export function App() {
  const [view, setView] = useState(viewFromHash)
  const [attempt, setAttempt] = useState(0)
  const [health, setHealth] = useState<Health | null>(null)
  const [healthError, setHealthError] = useState('')
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null)
  const [evaluationError, setEvaluationError] = useState('')

  useEffect(() => {
    function navigate() {
      if (window.location.hash === '#main') return
      setView(viewFromHash())
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', navigate)
    return () => window.removeEventListener('hashchange', navigate)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    async function connect() {
      try {
        const info = await api.health(controller.signal)
        if (controller.signal.aborted) return
        setHealth(info)
        if (info.status === 'ready') {
          try {
            const data = await api.evaluation(controller.signal)
            if (!controller.signal.aborted) setEvaluation(data)
          } catch (cause) {
            if (!controller.signal.aborted) setEvaluationError(message(cause))
          }
        }
      } catch (cause) {
        if (!controller.signal.aborted) setHealthError(message(cause))
      }
    }
    void connect()
    return () => controller.abort()
  }, [attempt])

  const ready = health?.status === 'ready'
  const offline = healthError || health?.status === 'unavailable'
  const status = ready ? 'Mô hình sẵn sàng' : offline ? 'Chưa kết nối mô hình' : 'Đang kết nối'

  function retry() {
    setHealth(null)
    setHealthError('')
    setEvaluation(null)
    setEvaluationError('')
    setAttempt((count) => count + 1)
  }

  function navigate(event: MouseEvent<HTMLAnchorElement>, destination: View) {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    if (window.location.hash !== `#${destination}`) {
      window.history.pushState(null, '', `#${destination}`)
      setView(destination)
    }
    window.scrollTo(0, 0)
    document.getElementById('main')?.focus({ preventScroll: true })
  }

  return <div className="app-shell">
    <a className="skip-link" href="#main">Đến nội dung chính</a>
    <aside className="sidebar">
      <a href="#phan-tich" onClick={(event) => navigate(event, 'phan-tich')} className="brand">
        <img src="/mark.svg" alt="" width="40" height="40" />
        <span><strong>ReviewScope</strong><small>SHOPEE INSIGHTS</small></span>
      </a>
      <p className="eyebrow nav-label">KHÔNG GIAN LÀM VIỆC</p>
      <nav aria-label="Điều hướng chính" className="nav-list">
        {(Object.entries(views) as [View, typeof views[View]][]).map(([key, { title, icon: Icon }]) => (
          <a key={key} href={`#${key}`} onClick={(event) => navigate(event, key)} aria-current={key === view ? 'page' : undefined}>
            <Icon size={19} aria-hidden="true" /><span>{title}</span><ChevronRight className="nav-arrow" size={15} aria-hidden="true" />
          </a>
        ))}
      </nav>
      <div className="sidebar-note">
        <span className="side-note-icon"><Activity size={17} aria-hidden="true" /></span>
        <span><strong>{health?.model?.name ?? 'Phân loại cảm xúc'}</strong><small>Chỉ dùng nội dung đánh giá</small></span>
      </div>
    </aside>
    <div className="main-shell">
      <header className="topbar"><div className="page-width topbar-inner">
        <div className="breadcrumbs"><span>ReviewScope</span><ChevronRight size={15} aria-hidden="true" /><strong>{views[view].title}</strong></div>
        <span className={`api-status ${ready ? 'is-ready' : offline ? 'is-offline' : ''}`} role="status"><span className="status-dot" />{status}</span>
      </div></header>
      <main className="page-width workspace" id="main" tabIndex={-1}>
        <Hero view={view} />
        {offline && <aside className="notice outage">
          <CircleHelp size={21} aria-hidden="true" />
          <p>{healthError || 'API đang chạy nhưng chưa nạp được mô hình.'}</p>
          <button type="button" className="button secondary" onClick={retry}><RefreshCw size={16} aria-hidden="true" />Thử lại</button>
        </aside>}
        <div hidden={view !== 'phan-tich'}><SingleReview ready={ready} modelName={health?.model?.name} /></div>
        <div hidden={view !== 'csv'}><BatchReviews ready={ready} /></div>
        <div hidden={view !== 'mo-hinh'}><ModelEvaluation evaluation={evaluation} onRetry={evaluationError && ready ? retry : undefined} error={evaluationError || healthError || (offline ? 'Chưa nạp được mô hình để xem đánh giá.' : '')} /></div>
        <footer className="footer"><strong>ReviewScope</strong><span>Phân tích cảm xúc · Shopee Việt Nam</span></footer>
      </main>
    </div>
  </div>
}
