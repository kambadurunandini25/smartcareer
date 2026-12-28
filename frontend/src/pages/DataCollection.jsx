import { useRef, useState } from 'react'
import { CalendarRange, CheckCircle2, Database, Download, FileUp, Info, LogIn, LogOut, RefreshCw, Sparkles, Table2 } from 'lucide-react'
import { api } from '../services/api'
import { useAsync } from '../hooks/useAsync'
import { useApp } from '../context/AppContext'
import MappingDialog from '../components/MappingDialog'
import { Badge, Card, EmptyState, PageHeader, StatCard, Async } from '../components/ui'

const RAW_COLS = ['job_title', 'company', 'location', 'salary', 'experience', 'job_description', 'required_skills', 'posting_date', 'employment_type', 'industry']
const CLEAN_COLS = ['posting_id', 'role', 'seniority', 'company', 'location', 'salary_min_lpa', 'salary_max_lpa', 'experience_level', 'posting_date', 'employment_type', 'industry']

function PreviewTable({ stage }) {
  const rows = useAsync(() => api.dataPreview(stage), [stage])
  return (
    <Async state={rows}>{(d) => {
      const cols = stage === 'raw' ? Object.keys(d.rows[0] || {}).slice(0, 12) : CLEAN_COLS     // raw = the file's own columns
      return (
      <div className="table-wrap"><table>
        <thead><tr>{cols.map((c) => <th key={c}>{c.replace(/_/g, ' ')}</th>)}</tr></thead>
        <tbody>{d.rows.map((r, i) => (
          <tr key={i}>{cols.map((c) => {
            const v = r[c]
            const text = v === null || v === undefined || v === '' || v === 'nan' ? '-' : String(v)
            return <td key={c} title={text} style={{ maxWidth: 190, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{text}</td>
          })}</tr>
        ))}</tbody>
      </table></div>
      )
    }}</Async>
  )
}

export default function DataCollection() {
  const { isAdmin, runAsAdmin, openLogin, adminLogout } = useApp()
  const status = useAsync(api.dataStatus, [])
  const [stage, setStage] = useState('raw')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState('')
  const [drag, setDrag] = useState(false)
  const [version, setVersion] = useState(0)    // bump to refresh previews
  const [pending, setPending] = useState(null)    // { file, info } while the column-mapping dialog is open
  const fileRef = useRef(null)

  const run = async (fn, message) => {
    setBusy(true); setError(''); setDone('')
    try { const res = await runAsAdmin(fn); setDone(message + (res?.note ? ' ' + res.note : '')); status.reload(); setVersion((v) => v + 1) }
    catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  // step 1: read the file's columns (asks for the admin login if needed) -> step 2: the student/admin confirms the mapping -> import
  const onFile = async (f) => {
    if (!f) return
    setBusy(true); setError(''); setDone('')
    try { const info = await runAsAdmin(() => api.inspectDataset(f)); setPending({ file: f, info }) }
    catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  const doImport = (mapping, techOnly) => { const f = pending.file; setPending(null); run(() => api.uploadDataset(f, mapping, techOnly), `${f.name} was validated, cleaned and analysed.`) }
  const s = status.data

  return (
    <>
      <PageHeader title="Job Data Collection" subtitle="Module 1 - Load job-market data from a CSV file. A sample dataset is included so the project runs immediately; an administrator can upload a new one at any time."
        actions={<>
          {status.data?.database && <Badge tone="blue">Database: {status.data.database}</Badge>}
          {isAdmin ? <button className="btn btn-outline btn-sm" onClick={adminLogout}><LogOut size={14} /> Admin: log out</button> : <button className="btn btn-outline btn-sm" onClick={openLogin}><LogIn size={14} /> Admin login</button>}
          <a className="btn btn-outline" href={api.sampleCsvUrl}><Download size={16} /> Download sample CSV</a>
        </>} />
      <Async state={status}>{(d) => (
        <div className="grid grid-4">
          <StatCard icon={Database} tone="purple" label="Current dataset" value={d.loaded ? d.clean_rows.toLocaleString() : 0} hint={d.loaded ? d.source : 'Nothing loaded'} />
          <StatCard icon={Table2} tone="blue" label="Rows in file" value={d.loaded ? d.raw_rows.toLocaleString() : 0} hint="Before cleaning" />
          <StatCard icon={CalendarRange} tone="mint" label="Posting dates" value={d.loaded ? d.date_from.slice(0, 7) : '-'} hint={d.loaded ? `to ${d.date_to.slice(0, 7)}` : ''} />
          <StatCard icon={Sparkles} tone="pink" label="Skills found" value={d.loaded ? d.skills_found : 0} hint="From job descriptions" />
        </div>
      )}</Async>

      <div className="grid split mt">
        <Card title="Upload a new dataset" subtitle="Administrator action (login required) - replaces the current dataset">
          <div className={`dropzone ${drag ? 'drag' : ''}`} onClick={() => fileRef.current?.click()} role="button" tabIndex={0}
            onKeyDown={(e) => e.key === 'Enter' && fileRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)}
            onDrop={(e) => { e.preventDefault(); setDrag(false); onFile(e.dataTransfer.files[0]) }}>
            <FileUp size={32} color="var(--purple)" />
            <strong>{busy ? 'Working - large files can take up to a minute...' : 'Drop a CSV file or click to browse'}</strong>
            <span className="muted small">Any job-postings CSV (max 60 MB) - you will match its columns to the standard fields next</span>
            <input ref={fileRef} type="file" accept=".csv" hidden aria-label="Dataset CSV" onChange={(e) => { onFile(e.target.files[0]); e.target.value = '' }} />
          </div>
          {error && <div className="banner mt-sm" role="alert" style={{ background: 'var(--red-light)', color: 'var(--on-red)' }}><Info size={18} /><span>{error}</span></div>}
          {done && <div className="banner mt-sm" role="status" style={{ background: 'var(--mint-light)', color: 'var(--on-mint)' }}><CheckCircle2 size={18} /><span>{done}</span></div>}
          <button className="btn btn-outline mt-sm" disabled={busy} onClick={() => run(() => api.loadSample(), 'The sample dataset was reloaded.')}><RefreshCw size={16} /> Reload sample dataset</button>

          <p className="small mt" style={{ fontWeight: 700 }}>Required fields</p>
          <div className="chips mt-sm">{(s?.required_fields || RAW_COLS).map((f) => <Badge key={f} tone="purple">{f}</Badge>)}</div>
          <p className="tiny muted mt-sm">Your file's columns are detected automatically (e.g. "title", "Key Skills", "listed_time") and you can correct them before importing. Job title and posting date are required, plus a job description or skills column.</p>
        </Card>

        <Card title="Dataset preview" subtitle="First 10 rows - compare the raw file with the cleaned result"
          action={<div className="tabs"><button className={`tab ${stage === 'raw' ? 'on' : ''}`} onClick={() => setStage('raw')}>Raw (as uploaded)</button><button className={`tab ${stage === 'clean' ? 'on' : ''}`} onClick={() => setStage('clean')}>Cleaned</button></div>}>
          {s && !s.loaded ? <EmptyState title="No dataset loaded" text="Reload the sample dataset or upload a CSV." /> : <PreviewTable key={`${stage}-${version}`} stage={stage} />}
        </Card>
      </div>
      {pending && <MappingDialog info={pending.info} onCancel={() => setPending(null)} onImport={doImport} />}
    </>
  )
}
