import type { ChunkItem } from '../types/admin'
export default function ChunkPreview({ chunks }: { chunks: ChunkItem[] }) {
  return <div className="chunk-list">{chunks.map((chunk) => <article className="chunk-card" key={chunk.id}><div><strong>{chunk.id}</strong><span>{chunk.article}</span><small>{chunk.token_count}토큰</small></div><p>{chunk.text}</p></article>)}</div>
}
