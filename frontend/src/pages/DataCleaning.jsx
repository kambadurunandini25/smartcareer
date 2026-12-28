import { ArrowRight, CopyMinus, Eraser, ListChecks, Table2 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { Async, Badge, Card, ChartTooltipStyle, PageHeader, StatCard } from '../components/ui'

export default function DataCleaning() {
  const rep = useAsync(api.cleaningReport, [])
  return (
    <>
      <PageHeader title="Data Cleaning & Preprocessing" subtitle="Module 2 - The raw job data is cleaned before any analysis: duplicates removed, missing values handled, and titles, skills and text standardized." />
      <Async state={rep} loadingText="Loading the cleaning report...">{(r) => {
        const dropped = Object.values(r.dropped || {}).reduce((a, b) => a + b, 0)
        const afterExact = r.rows_in - r.duplicates_exact
        const afterDrop = afterExact - dropped
        const funnel = [
          { stage: 'Raw rows', rows: r.rows_in }, { stage: 'No exact dups', rows: afterExact },
          { stage: 'Usable rows', rows: afterDrop }, { stage: 'No near dups', rows: r.rows_out },
        ]
        return (
          <>
            <div className="grid grid-4">
              <StatCard icon={Table2} tone="blue" label="Raw rows" value={r.rows_in} />
              <StatCard icon={CopyMinus} tone="pink" label="Duplicates removed" value={r.duplicates_exact + r.duplicates_near} hint={`${r.duplicates_exact} exact + ${r.duplicates_near} near`} />
              <StatCard icon={Eraser} tone="purple" label="Unusable rows removed" value={dropped} hint="No title / date / skills info" />
              <StatCard icon={ListChecks} tone="mint" label="Clean rows ready" value={r.rows_out} hint="Used by all later modules" />
            </div>

            <div className="grid grid-2 mt">
              <Card title="What the cleaning pipeline does" subtitle="Steps run in this order, with the number of values affected">
                <ol className="step-list">{r.steps.map((s, i) => (
                  <li key={s.name}><span className="n">{i + 1}</span><div><strong className="small">{s.name}</strong><p className="tiny muted">{s.detail}</p></div><Badge tone="purple">{s.affected.toLocaleString()}</Badge></li>
                ))}</ol>
              </Card>
              <Card title="Rows at each stage" subtitle="How the dataset shrinks as bad data is removed">
                <div className="chart-box"><ResponsiveContainer>
                  <BarChart data={funnel} margin={{ top: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" vertical={false} /><XAxis dataKey="stage" tick={{ fontSize: 11 }} interval={0} /><YAxis tick={{ fontSize: 11 }} domain={[0, 'auto']} />
                    <Tooltip contentStyle={ChartTooltipStyle} />
                    <Bar dataKey="rows" radius={[8, 8, 0, 0]}>{funnel.map((_, i) => <Cell key={i} fill={i === funnel.length - 1 ? '#38d9a9' : '#a29bfe'} />)}</Bar>
                  </BarChart>
                </ResponsiveContainer></div>
              </Card>
            </div>

            <div className="grid grid-3 mt">
              <Card title="Job titles standardized" subtitle={`${r.titles.unique_before} spellings -> ${r.titles.unique_after} standard roles`}>
                {r.titles.examples.slice(0, 7).map((e) => (
                  <div className="arrow-row" key={e.before + e.after}><span className="muted">{e.before}</span><ArrowRight size={14} /><span className="to">{e.after}</span></div>
                ))}
                {r.titles.other > 0 && <p className="tiny muted mt-sm">{r.titles.other} postings did not match any tech role and are labelled "Other" (excluded from role analysis).</p>}
              </Card>
              <Card title="Skill names combined" subtitle={`${r.skills.unique_before} spellings -> ${r.skills.unique_after} standard skills`}>
                {r.skills.merge_examples.slice(0, 5).map((m) => (
                  <div key={m.canonical} style={{ marginBottom: 12 }}>
                    <div className="chips">{m.variants.slice(0, 5).map((v) => <Badge key={v} tone="gray">{v}</Badge>)}</div>
                    <p className="small" style={{ marginTop: 4 }}><ArrowRight size={13} style={{ verticalAlign: -2 }} /> <strong style={{ color: 'var(--on-mint)' }}>{m.canonical}</strong></p>
                  </div>
                ))}
              </Card>
              <Card title="Descriptions cleaned" subtitle={`${r.descriptions.with_html.toLocaleString()} had HTML, ${r.descriptions.with_symbols.toLocaleString()} had symbols`}>
                {r.descriptions.examples.slice(0, 2).map((e, i) => (
                  <div key={i} style={{ marginBottom: 12 }}>
                    <p className="tiny muted">Before</p><div className="codebox">{e.before}</div>
                    <p className="tiny muted" style={{ marginTop: 6 }}>After</p><div className="codebox">{e.after}</div>
                  </div>
                ))}
              </Card>
            </div>

            <Card className="mt" title="Missing values and how they were handled" subtitle="Every field has a documented rule">
              <div className="table-wrap"><table>
                <thead><tr><th>Field</th><th>Affected</th><th>Action taken</th></tr></thead>
                <tbody>{r.missing_actions.map((m) => <tr key={m.field}><td><strong>{m.field}</strong></td><td>{m.missing.toLocaleString()}</td><td>{m.action}</td></tr>)}</tbody>
              </table></div>
            </Card>
          </>
        )
      }}</Async>
    </>
  )
}
