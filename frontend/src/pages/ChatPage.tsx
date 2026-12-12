import { useEffect, useState } from 'react'
import ChatPanel from '../components/ChatPanel'
import { getStatus, sendQuestion } from '../services/api'
import type { IndexStatus } from '../types/admin'
export default function ChatPage() {
  const [status, setStatus] = useState<IndexStatus | null>(null); const [error, setError] = useState('')
  useEffect(() => { getStatus().then(setStatus).catch((e) => setError(e.message)) }, [])
  const ready = status?.status === 'ready'
  return <section className="page chat-page"><div className="page-heading"><div><span className="page-eyebrow">임직원 서비스 / 사내규정</span><h1>사내규정 안내</h1><p>사내 규정을 검색하고 답변의 근거 조항을 확인하세요.</p></div><span className={`status-pill ${ready ? 'online' : ''}`}><i />{ready ? '색인 준비 완료' : '색인 준비 필요'}</span></div>{(error || !ready) && <div className="notice">{error || '문서 관리에서 규정 문서를 등록하고 색인을 완료해 주세요.'}</div>}<ChatPanel onAsk={sendQuestion} disabled={!ready} /></section>
}
