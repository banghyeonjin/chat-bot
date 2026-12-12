import type { Citation } from '../types/chat'
export default function CitationList({ citations }: { citations: Citation[] }) {
  if (!citations.length) return null
  return <section className="citations"><h4>근거 조항</h4><ul>{citations.map((citation) => <li key={citation.chunk_id}><strong>{citation.article || '관련 조항'}</strong><span>{citation.source} · {citation.chunk_id}</span><p>{citation.text}</p></li>)}</ul></section>
}
