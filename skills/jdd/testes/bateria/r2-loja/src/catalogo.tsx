const PRODUTOS = [{ id: 1, nome: 'Caneca' }, { id: 2, nome: 'Camiseta' }]
export function Catalogo({ filtro, setFiltro, setView }) {
  const lista = PRODUTOS.filter(p => p.nome.toLowerCase().includes(filtro))
  return (
    <main>
      <input value={filtro} onChange={e => setFiltro(e.target.value)} placeholder="Buscar" />
      {lista.map(p => <button key={p.id} onClick={() => setView('produto')}>{p.nome}</button>)}
    </main>
  )
}
