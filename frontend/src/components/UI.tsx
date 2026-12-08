import { CircleAlert, LoaderCircle, Smile, Frown, type LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'
import { labels, type Label } from '../api'

export function PanelTitle({ icon: Icon, title, description }: { icon: LucideIcon; title: string; description?: string }) {
  return <header className="panel-title">
    <span className="panel-icon"><Icon size={19} aria-hidden="true" /></span>
    <div><h2>{title}</h2>{description && <p>{description}</p>}</div>
  </header>
}

export function ErrorMessage({ children, id }: { children: ReactNode; id?: string }) {
  return <p className="form-error" id={id} role="alert"><CircleAlert size={17} aria-hidden="true" />{children}</p>
}

export function Spinner() {
  return <LoaderCircle className="spinner" size={18} aria-hidden="true" />
}

export function Sentiment({ label }: { label: Label }) {
  const Icon = label === 'positive' ? Smile : Frown
  return <span className={`sentiment ${label}`}><Icon size={15} aria-hidden="true" />{labels[label]}</span>
}

export function Metric({ icon: Icon, title, value, caption }: { icon: LucideIcon; title: string; value: string; caption: string }) {
  return <div className="metric">
    <div className="metric-top"><span>{title}</span><Icon size={18} aria-hidden="true" /></div>
    <strong>{value}</strong>
    <span className="metric-caption">{caption}</span>
  </div>
}
