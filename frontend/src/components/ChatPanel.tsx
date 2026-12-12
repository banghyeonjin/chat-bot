import { useEffect, useRef, useState, type FormEvent } from 'react'
import type { ChatResponse } from '../types/chat'
import CitationList from './CitationList'
type Message = { role: 'user' | 'assistant'; text: string; result?: ChatResponse }
const suggestedQuestions = [
  { category: '법인카드', text: '법인카드는 몇 시 이후 사용이 제한되나요?' },
  { category: '복리후생', text: '복리후생비 지원 한도를 알려줘' },
  { category: '휴가·근태', text: '연차유급휴가는 어떻게 부여되나요?' },
]
export default function ChatPanel({ onAsk, disabled }: { onAsk: (question: string) => Promise<ChatResponse>; disabled: boolean }) {
  const [messages, setMessages] = useState<Message[]>([]); const [question, setQuestion] = useState(''); const [busy, setBusy] = useState(false); const [error, setError] = useState('')
  const messagesRef = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const panel = messagesRef.current
    if (panel) panel.scrollTop = panel.scrollHeight
  }, [messages.length, busy])
  const submit = async (event: FormEvent) => {
    event.preventDefault(); const value = question.trim(); if (!value || busy || disabled) return
    setMessages((current) => [...current, { role: 'user', text: value }]); setQuestion(''); setBusy(true); setError('')
    try { const result = await onAsk(value); setMessages((current) => [...current, { role: 'assistant', text: result.answer, result }]) }
    catch (reason) { setError(reason instanceof Error ? reason.message : '질문을 처리하지 못했습니다.') }
    finally { setBusy(false) }
  }
  return <div className="chat-card">
    <aside className="chat-side">
      <div className="side-eyebrow">임직원 서비스</div>
      <div className="side-mark">H</div>
      <h2>사내규정<br />안내 챗봇</h2>
      <p className="side-description">필요한 규정을 찾고 답변의 근거 조항을 확인하세요.</p>
      <div className="side-divider" />
      <div className="side-section-label">빠른 질문</div>
      <div className="suggestions">{suggestedQuestions.map((item, index) => <button key={item.text} disabled={disabled} onClick={() => setQuestion(item.text)}><span className="suggestion-index">0{index + 1}</span><span className="suggestion-copy"><b>{item.category}</b><small>{item.text}</small></span><span className="suggestion-arrow" aria-hidden="true">↗</span></button>)}</div>
      <div className="side-footer">사내규정 안내 · 임직원 전용</div>
    </aside>
    <div className="chat-main">
      <div className="chat-main-head"><div><span className="welcome-kicker">규정 안내</span><strong>새 상담</strong></div><span className="source-status">등록 문서 기반</span></div>
      <div className="chat-messages" ref={messagesRef}>
        {messages.length === 0 && <div className="welcome"><span className="welcome-kicker">사내규정 안내</span><h2>무엇을 확인할까요?</h2><p>궁금한 내용을 입력하면 관련 규정과 출처를 함께 안내합니다.</p><div className="welcome-ruleline" /></div>}
        {messages.map((message, index) => <article key={index} className={`message ${message.role}`}><div className="avatar">{message.role === 'user' ? '나' : 'H'}</div><div className="bubble"><p>{message.text}</p>{message.result && <CitationList citations={message.result.citations} />}</div></article>)}
        {busy && <div className="message assistant"><div className="avatar">H</div><div className="bubble muted">규정을 검색해 답변을 준비하고 있습니다…</div></div>}{error && <div className="error-banner">{error}</div>}
      </div>
      <form className="composer" onSubmit={submit}><textarea aria-label="사내규정 질문" value={question} onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void submit(e) } }} placeholder={disabled ? '문서 관리에서 규정 색인을 먼저 준비해 주세요.' : '사내 규정에 대해 질문해 주세요.'} disabled={disabled || busy} rows={2} /><button type="submit" disabled={disabled || busy || !question.trim()} aria-label="질문 전송">전송</button><small>Enter 전송 · Shift + Enter 줄바꿈</small></form>
    </div>
  </div>
}
