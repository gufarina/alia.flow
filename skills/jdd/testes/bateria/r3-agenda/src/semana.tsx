import { useState } from 'react'
import { Evento } from './evento'
export function Semana() {
  const [eventos, setEventos] = useState([{ id: 1, titulo: 'Dentista' }])
  return (
    <main>
      <button className="icone">Configurar semana</button>
      {eventos.map(e => <Evento key={e.id} titulo={e.titulo} onApagar={() => setEventos(eventos.filter(x => x.id !== e.id))} />)}
      <p>{eventos.length} eventos</p>
    </main>
  )
}
