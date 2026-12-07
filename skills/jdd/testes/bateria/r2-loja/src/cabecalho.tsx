export function Cabecalho({ moeda, setMoeda, setView }) {
  return (
    <header>
      <button onClick={() => setView('catalogo')}>Loja</button>
      <button onClick={() => setView('carrinho')}>Carrinho</button>
      <select value={moeda} onChange={e => setMoeda(e.target.value)}>
        <option value="BRL">Real</option>
        <option value="USD">Dólar</option>
      </select>
      <button role="switch" aria-checked="false" className="chave">Modo escuro</button>
    </header>
  )
}
