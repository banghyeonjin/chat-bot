export type Citation = { chunk_id: string; source: string; article: string; text: string }
export type ChatResponse = { status: string; answer: string; citations: Citation[]; message?: string | null }
