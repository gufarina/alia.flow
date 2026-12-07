import { useState } from 'react'
export function Entrar() {
  const [aberto, setAberto] = useState(false)
  const enviar = (fd) => fetch('/api/entrar', { method: 'POST', body: fd })
  return (
    <Formulario acao={enviar}>
      <input name="email" type="email" />
      <ul role="listbox">
        <li role="option"><button onClick={() => setAberto(true)}>Opção</button></li>
      </ul>
      <div className="card" onClick={() => setAberto(!aberto)}>Abrir projeto</div>
      {aberto && <p>aberto</p>}
    </Formulario>
  )
}
function Formulario({ acao, children }) { return <form action={acao}>{children}</form> }
