import { useState } from 'react'
import { Dialog } from './Dialog'
export function App() {
  const [view, setView] = useState('lista')
  const [ajuda, setAjuda] = useState(false)
  return (
    <div>
      <button onClick={() => setView('busca')}>Buscar</button>
      <button onClick={() => setAjuda(true)}>Ajuda</button>
      {view === 'lista' && <ListaView setView={setView} />}
      {view === 'busca' && <BuscaView setView={setView} />}
      {view === 'detalhe' && <DetalheView />}
      {view === 'perdida' && <PerdidaView />}
      <Dialog aberto={ajuda} aoFechar={() => setAjuda(false)} titulo="Ajuda" />
    </div>
  )
}
