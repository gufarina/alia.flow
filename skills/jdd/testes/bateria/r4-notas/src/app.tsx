import { useState } from 'react'
import { Lista } from './lista'
import { Nota } from './nota'
import { Ajustes } from './ajustes'
export function App() {
  const [view, setView] = useState('lista')
  const [busca, setBusca] = useState('')
  const [tema, setTema] = useState('claro')
  return (
    <div className={tema}>
      <aside>
        <button onClick={() => setView('lista')}>Notas</button>
        <button onClick={() => setView('ajustes')}>Ajustes</button>
        <button onClick={() => setTema('claro')}>Claro</button>
        <button onClick={() => setTema('escuro')}>Escuro</button>
      </aside>
      {view === 'lista' && <Lista busca={busca} setBusca={setBusca} setView={setView} />}
      {view === 'nota' && <Nota setView={setView} setBusca={setBusca} />}
      {view === 'ajustes' && <Ajustes tema={tema} setTema={setTema} />}
    </div>
  )
}
