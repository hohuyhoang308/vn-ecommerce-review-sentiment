import { BarChart3, Crosshair, Database, Grid2X2, ShieldCheck, Target } from 'lucide-react'
import { decimal, integer, labels, percent, type Evaluation } from '../api'
import { ErrorMessage, Metric, PanelTitle, Spinner } from '../components/UI'

const sources: Record<string, string> = {
  kaggle_dduongdev_v1: 'Kaggle · dduongdev',
  kaggle_khuongxuandinh_v1: 'Kaggle · Khương Xuân Đinh',
  github_nhtlongcs_v1: 'GitHub · nhtlongcs',
  shopee_vn_collected: 'Nhóm tự thu',
}

export function ModelEvaluation({ evaluation, error, onRetry }: { evaluation: Evaluation | null; error: string; onRetry?: () => void }) {
  const selected = evaluation?.scores.find((score) => score.selected)
  if (!evaluation || !selected) return <section className="panel">
    <PanelTitle icon={BarChart3} title="Kết quả trên tập kiểm thử" />
    {error ? <ErrorMessage>{error}</ErrorMessage> : <p className="loading-copy" role="status"><Spinner />Đang tải kết quả kiểm thử…</p>}
    {onRetry && <button type="button" className="button secondary" onClick={onRetry}>Tải lại kết quả kiểm thử</button>}
  </section>

  const originCounts = Object.entries(evaluation.model.train_sources)
  const sorted = [...evaluation.scores].sort((a, b) => b.macro_f1 - a.macro_f1)
  const hasComparison = sorted.length > 1

  return <>
    <div className="metric-grid" aria-label="Chỉ số trên tập kiểm thử">
      <Metric title="Macro-F1" icon={Target} value={decimal.format(selected.macro_f1)} caption="F1 trung bình của hai nhãn" />
      <Metric title="Độ chính xác" icon={Crosshair} value={percent.format(selected.accuracy)} caption="Tỷ lệ dự đoán đúng" />
      <Metric title="Recall tiêu cực" icon={ShieldCheck} value={percent.format(selected.recall_negative)} caption="Tỷ lệ tìm đúng đánh giá tiêu cực" />
      <Metric title="Tập kiểm thử" icon={Database} value={integer.format(evaluation.test_rows)} caption="Đánh giá độc lập với tập train" />
    </div>
    <div className="evidence-grid">
      <section className="panel comparison-panel">
        <PanelTitle icon={BarChart3} title={hasComparison ? 'So sánh mô hình' : 'Mô hình đang dùng'}
          description={hasComparison ? 'Xếp theo Macro-F1 trên cùng tập kiểm thử.' : undefined} />
        <ul className="score-list">{sorted.map((score) => <li key={score.id} className={score.selected ? 'winner' : ''}>
          <div><span>{score.name}{score.selected && <span className="chosen">Đã chọn</span>}</span><strong>{decimal.format(score.macro_f1)}</strong></div>
          <div className="score-track" aria-hidden="true"><span style={{ width: `${score.macro_f1 * 100}%` }} /></div>
        </li>)}</ul>
      </section>
      <section className="panel confusion-panel">
        <PanelTitle icon={Grid2X2} title="Ma trận nhầm lẫn" description="Hàng là nhãn thật, cột là dự đoán." />
        <table className="matrix">
          <thead><tr><th scope="col">Nhãn thật</th>{evaluation.labels.map((label) => <th scope="col" key={label}>{labels[label]}</th>)}</tr></thead>
          <tbody>{evaluation.labels.map((label, row) => <tr key={label}>
            <th scope="row">{labels[label]}</th>
            {evaluation.labels.map((predicted, column) => <td key={predicted} className={column === row ? 'match' : 'mismatch'}>{integer.format(evaluation.matrix[row][column])}</td>)}
          </tr>)}</tbody>
        </table>
        <p className="meta-note">Các ô trên đường chéo là số dự đoán đúng.</p>
      </section>
    </div>
    <section className="panel source-panel">
      <PanelTitle icon={Database} title="Nguồn dữ liệu huấn luyện" description={evaluation.model.dataset} />
      {originCounts.length ? <ul className="source-list">{originCounts.map(([source, count]) => (
        <li key={source}><span>{sources[source] ?? source}</span><strong>{integer.format(count)} đánh giá</strong></li>
      ))}</ul> : <p className="meta-note">Bundle này chưa lưu số đánh giá theo nguồn.</p>}
      <p className="meta-note">Điểm kiểm thử chỉ phản ánh tập dữ liệu trên; không đại diện cho toàn bộ đánh giá Shopee.</p>
    </section>
  </>
}
