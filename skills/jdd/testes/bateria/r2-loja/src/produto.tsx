export function Produto({ setView, setFiltro }) {
  return (
    <article>
      <h2>Caneca</h2>
      <button onClick={() => { setFiltro(''); setView('catalogo') }}>Voltar</button>
    </article>
  )
}
