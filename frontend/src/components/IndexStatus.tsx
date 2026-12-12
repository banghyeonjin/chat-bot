import type { IndexStatus as Status } from '../types/admin'
export default function IndexStatus({ status }: { status: Status | null }) {
  const statusLabel = status?.status === 'ready' ? '준비 완료' : status?.status === 'processing' ? '처리 중' : status?.status === 'failed' ? '실패' : status?.status === 'connection_lost' ? '연결 끊김' : '확인 중'
  const statusDetail = status?.status === 'ready' ? '채팅에서 규정 질문을 할 수 있습니다.' : status?.status === 'processing' ? '문서 임베딩을 생성하고 있습니다.' : status?.status === 'failed' ? '색인 작업 상태를 확인해 주세요.' : '백엔드 상태를 확인하고 있습니다.'
  return <div className="status-grid"><div className="metric"><span>색인 상태</span><strong>{statusLabel}</strong><small>{statusDetail}{status?.updated_at ? ` · 최근 갱신 ${status.updated_at}` : ''}</small></div><div className="metric"><span>활성 임베딩 모델</span><strong>{status?.embedding_model ?? '미설정'}</strong><small>문서와 질문에 같은 모델 사용</small></div><div className="metric"><span>저장된 청크</span><strong>{status?.chunk_count ?? 0}</strong><small>{status?.vector_db ?? 'ChromaDB 메모리 저장'}</small></div></div>
}
