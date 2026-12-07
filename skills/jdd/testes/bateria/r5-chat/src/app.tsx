import { useState, useEffect } from 'react'
import { Conversas } from './conversas'
import { Conversa } from './conversa'
import { Perfil } from './perfil'
export function App() {
  const [view, setView] = useState('conversas')
  const [rascunho, setRascunho] = useState('')
  const [modal, setModal] = useState(false)
  useEffect(() => {
    const esc = (e) => { if (e.key === 'Escape') setModal(false) }
    document.addEventListener('keydown', esc)
    return () => document.removeEventListener('keydown', esc)
  }, [])
  return (
    <div>
      <button onClick={() => setModal(true)}>Novidades</button>
      {view === 'conversas' && <Conversas setView={setView} />}
      {view === 'conversa' && <Conversa rascunho={rascunho} setRascunho={setRascunho} setView={setView} onEnviarFoto={() => {}} />}
      {view === 'perfil' && <Perfil />}
      {modal && <div className="fundo" onClick={() => setModal(false)}><p>Versão nova</p></div>}
    </div>
  )
}
