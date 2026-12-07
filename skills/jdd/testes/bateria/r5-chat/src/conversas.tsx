const LISTA = [{ id: 1, nome: 'Ana' }, { id: 2, nome: 'Rui' }]
export function Conversas({ setView }) {
  return (
    <ul>
      {LISTA.map(c => <li key={c.id} onClick={() => setView('conversa')}>{c.nome}</li>)}
    </ul>
  )
}
