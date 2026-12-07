export function ListaView({ setView, itens = [] }) {
  if (itens.length === 0) return <p>Nenhuma nota ainda</p>
  return <ul>{itens.map(i => <li key={i} onClick={() => setView('detalhe')}>{i}</li>)}</ul>
}
