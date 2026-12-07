export function BuscaView({ setView, loading = false }) {
  if (loading) return <p>carregando</p>
  return <button onClick={() => setView('detalhe')}>Abrir resultado</button>
}
