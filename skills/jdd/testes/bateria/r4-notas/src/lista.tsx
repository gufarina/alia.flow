export function Lista({ busca, setBusca, setView }) {
  return (
    <main>
      <form onSubmit={e => { e.preventDefault(); setBusca(busca.trim()) }}>
        <input value={busca} onChange={e => setBusca(e.target.value)} />
        <button type="submit">Buscar</button>
      </form>
      <button onClick={() => setView('nota')}>Abrir nota</button>
      <button>Compartilhar</button>
    </main>
  )
}
