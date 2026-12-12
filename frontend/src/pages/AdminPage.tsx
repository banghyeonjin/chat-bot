import { useCallback, useEffect, useState } from 'react'
import ChunkPreview from '../components/ChunkPreview'
import IndexStatus from '../components/IndexStatus'
import { getChunks, getModels, getStatus, startIndex, uploadDocument } from '../services/api'
import type { ChunkItem, IndexStatus as Status, ModelOption } from '../types/admin'
export default function AdminPage() {
  const [status, setStatus] = useState<Status | null>(null); const [chunks, setChunks] = useState<ChunkItem[]>([]); const [models, setModels] = useState<ModelOption[]>([])
  const [model, setModel] = useState('text-embedding-3-small'); const [busy, setBusy] = useState(false); const [message, setMessage] = useState(''); const [error, setError] = useState('')
  const [connectionLost, setConnectionLost] = useState(false)
  const indexing = busy || (status?.status === 'processing' && !connectionLost)
  const refresh = useCallback(async () => { const next = await getStatus(); setStatus(next); setConnectionLost(false); if (next.document_registered) setChunks(await getChunks()) }, [])
  useEffect(() => { void refresh().catch((e) => setError(e.message)); getModels().then((data) => { setModels(data.models); setModel(data.default) }).catch((e) => setError(e.message)) }, [refresh])
  useEffect(() => {
    if (status?.status !== 'processing') return
    let stopped = false
    let timer: number | undefined
    let failedStatusReads = 0
    const poll = async () => {
      try {
        const next = await getStatus()
        if (stopped) return
        failedStatusReads = 0
        setStatus(next)
        setConnectionLost(false)
        setError(next.error ?? '')
        if (next.status === 'ready' && !next.error) {
          setMessage('색인이 완료되었습니다. 규정 상담 화면에서 질문할 수 있습니다.')
          try { setChunks(await getChunks()) } catch (e) { setError(e instanceof Error ? e.message : '청크 상태를 불러오지 못했습니다.') }
        }
        if (next.status === 'failed') setError(next.error ?? '색인에 실패했습니다.')
        if (next.status === 'processing') timer = window.setTimeout(() => void poll(), 1000)
      } catch (e) {
        if (stopped) return
        failedStatusReads += 1
        const detail = e instanceof Error ? e.message : '알 수 없는 연결 오류'
        setError(`색인 상태 조회 실패 (${failedStatusReads}/5): ${detail}`)
        if (failedStatusReads >= 5) {
          setConnectionLost(true)
          setStatus((previous) => previous ? { ...previous, status: 'connection_lost', step: '백엔드 연결 확인 필요' } : previous)
          return
        }
        timer = window.setTimeout(() => void poll(), 1000)
      }
    }
    timer = window.setTimeout(() => void poll(), 1000)
    return () => { stopped = true; if (timer !== undefined) window.clearTimeout(timer) }
  }, [status?.status])
  const onFile = async (file?: File) => { if (!file) return; setBusy(true); setError(''); setMessage(''); try { const result = await uploadDocument(file); setChunks(result.chunks); setMessage(`문서가 확인되었습니다. ${result.chunk_count}개 청크 미리보기를 준비했습니다.`); await refresh() } catch (e) { setError(e instanceof Error ? e.message : '문서를 등록하지 못했습니다.') } finally { setBusy(false) } }
  const beginIndex = async () => {
    setBusy(true); setConnectionLost(false); setError(''); setMessage('색인을 처리 중입니다. 완료될 때까지 기다려 주세요.')
    try {
      const started = await startIndex(model)
      setStatus(started)
      if (started.status !== 'processing') {
        if (started.error) throw new Error(started.error)
        throw new Error('색인 작업을 시작하지 못했습니다.')
      }
    } catch (e) {
      const detail = e instanceof Error ? e.message : '색인에 실패했습니다.'
      setError(detail === 'Failed to fetch' ? '색인 API에 연결할 수 없습니다. 백엔드 서버와 logs/indexing.log를 확인해 주세요.' : detail)
      try { setStatus(await getStatus()) } catch { /* API 오류 메시지를 유지합니다. */ }
    } finally { setBusy(false) }
  }
  return <section className="page admin-page"><div className="page-heading"><div><span className="page-eyebrow">임직원 서비스 / 데이터</span><h1>규정 데이터 관리</h1><p>규정 문서를 청크로 나누고 임베딩해 메모리 벡터 데이터베이스에 색인합니다.</p></div></div>
    <IndexStatus status={status} /><div className="admin-grid">
      <section className="panel setup-panel"><div className="section-title"><div><h2>원문 문서 등록</h2><p>프로젝트에 지정된 Markdown 규정 문서를 등록합니다.</p></div></div><label className="upload-area"><input type="file" accept=".md,text/markdown,text/plain" onChange={(e) => void onFile(e.target.files?.[0])} disabled={indexing} /><span className="upload-icon">↑</span><strong>Markdown 파일 선택</strong><small>사내규정 원문 파일 (.md)</small></label><div className="rule-note">문서와 질문은 임베딩 및 답변 생성을 위해 OpenAI API로 전송됩니다. ChromaDB 색인은 백엔드 메모리에 저장되며 서버 재시작 후 사라집니다.</div></section>
      <section className="panel setup-panel"><div className="section-title"><div><h2>임베딩 모델 및 색인</h2><p>문서와 사용자 질문에 같은 임베딩 모델을 적용합니다.</p></div></div><label className="field-label" htmlFor="embedding-model">임베딩 모델</label><select id="embedding-model" value={model} onChange={(e) => setModel(e.target.value)} disabled={indexing}>{models.map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</select><button className="primary-button" onClick={() => void beginIndex()} disabled={indexing || !status?.document_registered}>{indexing ? '처리 중…' : status?.status === 'ready' ? '선택한 모델로 재색인' : '임베딩 및 색인 시작'}</button>{indexing && <div className="progress-line"><span className="spinner" />{status?.step ?? '색인 작업을 진행하고 있습니다.'}</div>}{message && <div className="success-message">{message}</div>}{error && <div className="error-banner">{error}</div>}</section>
    </div><section className="panel chunks-panel"><div className="section-title"><div><h2>청크 미리보기</h2><p>최대 30토큰 · 인접 청크 간 2토큰 겹침</p></div><span className="count-badge">{chunks.length}개 청크</span></div>{chunks.length ? <ChunkPreview chunks={chunks} /> : <div className="empty-state">규정 문서를 등록하면 청크 미리보기가 표시됩니다.</div>}</section>
  </section>
}
