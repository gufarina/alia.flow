export function Nota({ setView, setBusca }) {
  return (
    <article>
      <button onClick={() => { setBusca(''); setView('lista') }}>Voltar</button>
      <textarea defaultValue="texto" />
    </article>
  )
}
