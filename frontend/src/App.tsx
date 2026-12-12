import { useState } from 'react'
import ChatPage from './pages/ChatPage'
import AdminPage from './pages/AdminPage'
export default function App() {
  const [path, setPath] = useState(window.location.pathname)
  const navigate = (next: string) => { window.history.pushState({}, '', next); setPath(next) }
  window.onpopstate = () => setPath(window.location.pathname)
  const admin = path.startsWith('/admin')
  return <div className="app-shell"><header className="topbar"><a className="brand" href="/" onClick={(e) => { e.preventDefault(); navigate('/') }}><span className="brand-mark">H</span><span>HANGYEOL INVESTMENTS<small>사내규정 안내</small></span></a><nav aria-label="주 메뉴"><button className={!admin ? 'nav-link active' : 'nav-link'} onClick={() => navigate('/')}>규정 상담</button><button className={admin ? 'nav-link active' : 'nav-link'} onClick={() => navigate('/admin')}>문서 관리</button></nav></header><main>{admin ? <AdminPage /> : <ChatPage />}</main><footer>등록된 사내규정을 근거로 답변하며, 각 답변에서 관련 조항을 확인할 수 있습니다.</footer></div>
}
