import type { ChatResponse } from '../types/chat'
import type { ChunkItem, IndexStatus, ModelOption } from '../types/admin'
const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8001'
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init)
  if (!response.ok) { const data = await response.json().catch(() => null); throw new Error(data?.detail ?? `요청에 실패했습니다 (${response.status})`) }
  return response.json() as Promise<T>
}
export const sendQuestion = (question: string) => request<ChatResponse>('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }) })
export const getStatus = () => request<IndexStatus>('/api/admin/status')
export const getModels = () => request<{ models: ModelOption[]; default: string }>('/api/admin/models')
export const getChunks = () => request<ChunkItem[]>('/api/admin/chunks')
export async function uploadDocument(file: File) { const body = new FormData(); body.append('file', file); return request<{ filename: string; chunk_count: number; chunks: ChunkItem[] }>('/api/admin/document', { method: 'POST', body }) }
export const startIndex = (embedding_model: string) => request<IndexStatus>('/api/admin/index', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ embedding_model }) })
