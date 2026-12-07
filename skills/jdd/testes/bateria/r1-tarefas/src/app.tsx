import { useState } from 'react'
import { ListaView } from './lista-view'
import { NovaView } from './nova-view'
import { RelatorioView } from './relatorio-view'
export function App() {
  const [view, setView] = useState('lista')
  return (
    <div>
      <nav>
        <button onClick={() => setView('lista')}>Tarefas</button>
        <button onClick={() => setView('nova')}>Nova tarefa</button>
        <button className="btn">Exportar</button>
      </nav>
      {view === 'lista' && <ListaView setView={setView} />}
      {view === 'nova' && <NovaView aoSalvar={() => setView('lista')} />}
      {view === 'relatorio' && <RelatorioView />}
    </div>
  )
}
