import { ArrowUpRight, ScanLine } from 'lucide-react'

const variants = {
  'phan-tich': { number: '01', label: 'PHÂN TÍCH ĐÁNH GIÁ', title: 'Đọc vị cảm xúc', accent: 'từ đánh giá Shopee.', description: 'Nhận diện phản hồi tích cực và tiêu cực từ nội dung đánh giá tiếng Việt.' },
  'csv': { number: '02', label: 'XỬ LÝ HÀNG LOẠT', title: 'Nhiều đánh giá,', accent: 'một lần phân tích.', description: 'Tải tệp CSV để phân loại từng phản hồi và xuất kết quả về máy.' },
  'mo-hinh': { number: '03', label: 'ĐÁNH GIÁ MÔ HÌNH', title: 'Mô hình dự đoán', accent: 'chính xác đến đâu?', description: 'So sánh các phương pháp và xem mô hình đã chọn sai ở những trường hợp nào.' },
} as const

export type View = keyof typeof variants

function SignalArt() {
  return <svg className="hero-art" viewBox="0 0 480 256" fill="none" aria-hidden="true">
    <defs>
      <pattern id="signal-grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M 28 0 H 0 V 28" stroke="#b8644d" strokeOpacity=".21" /></pattern>
      <linearGradient id="signal-fill" x1="0" y1="57" x2="0" y2="220" gradientUnits="userSpaceOnUse"><stop stopColor="#f58358" stopOpacity=".26" /><stop offset="1" stopColor="#f58358" stopOpacity="0" /></linearGradient>
      <linearGradient id="signal-fade"><stop stopColor="white" stopOpacity="0" /><stop offset=".35" stopColor="white" /></linearGradient>
      <mask id="signal-mask"><path d="M0 0h480v256H0z" fill="url(#signal-fade)" /></mask>
    </defs>
    <g mask="url(#signal-mask)">
      <path d="M0 0h480v256H0z" fill="url(#signal-grid)" />
      <path d="M0 173h480M0 111h480" stroke="#ba6956" strokeOpacity=".34" strokeDasharray="4 7" />
      <path d="M0 181C48 185 65 159 99 152S139 183 172 157 201 111 227 110 254 145 282 128 310 63 338 62 365 101 393 90 429 38 480 27V256H0Z" fill="url(#signal-fill)" />
      <path d="M0 181C48 185 65 159 99 152S139 183 172 157 201 111 227 110 254 145 282 128 310 63 338 62 365 101 393 90 429 38 480 27" stroke="#f89272" strokeWidth="2.4" />
      <path d="M65 209C119 212 134 181 174 186S220 207 257 172 290 155 330 165 400 121 431 133 454 136 480 119" stroke="#9d514a" strokeWidth="1.5" />
      <circle cx="227" cy="110" r="4" fill="#fa9b7d" /><circle cx="338" cy="62" r="13" fill="#f89272" fillOpacity=".18" /><circle cx="338" cy="62" r="5" fill="#fbb098" />
    </g>
  </svg>
}

export function Hero({ view }: { view: View }) {
  const item = variants[view]
  return <section className="hero" aria-labelledby="view-title">
    <SignalArt />
    <div className="hero-copy">
      <p className="eyebrow hero-eyebrow"><ScanLine size={17} aria-hidden="true" />{item.label}</p>
      <h1 id="view-title">{item.title}<br /><em>{item.accent}</em></h1>
      <p className="hero-description">{item.description}</p>
    </div>
    <div className="hero-index" aria-hidden="true"><ArrowUpRight size={15} /> {item.number} / 03</div>
  </section>
}
