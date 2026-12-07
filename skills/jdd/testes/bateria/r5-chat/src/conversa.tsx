export function Conversa({ rascunho, setRascunho, setView, onEnviarFoto }) {
  return (
    <section>
      <button onClick={() => { setRascunho(''); setView('conversas') }}>Voltar</button>
      <input value={rascunho} onChange={e => setRascunho(e.target.value)} />
      <button onClick={onEnviarFoto}>Enviar foto</button>
    </section>
  )
}
