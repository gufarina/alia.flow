export function Ajustes({ tema, setTema }) {
  return (
    <section>
      <h2>Tema</h2>
      <button onClick={() => setTema('claro')}>Claro</button>
      <button onClick={() => setTema('escuro')}>Escuro</button>
      <p>Agora: {tema}</p>
    </section>
  )
}
