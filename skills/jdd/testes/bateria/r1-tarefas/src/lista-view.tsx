import { useState } from 'react'
export function ListaView({ setView }) {
  const [itens, setItens] = useState([{ id: 1, nome: 'Comprar pão' }])
  const remover = (id) => setItens(itens.filter(i => i.id !== id))
  return (
    <section>
      <ul>
        {itens.map(i => (
          <li key={i.id}>{i.nome} <button onClick={() => remover(i.id)}>Remover</button></li>
        ))}
      </ul>
      <button onClick={() => {}}>Arquivar concluídas</button>
      <div className="dica" onClick={() => setView('nova')}>Criar outra</div>
    </section>
  )
}
