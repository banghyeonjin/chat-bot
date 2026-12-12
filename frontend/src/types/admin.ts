export type ChunkItem = { id: string; text: string; article: string; source: string; token_count: number }
export type IndexStatus = { status: string; step: string; error?: string | null; embedding_model?: string | null; chunk_count: number; document_registered: boolean; indexed_at?: string | null; progress_current?: number; progress_total?: number; job_id?: string | null; updated_at?: string | null; vector_db: string }
export type ModelOption = { id: string; label: string }
