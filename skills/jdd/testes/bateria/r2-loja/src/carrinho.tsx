export function Carrinho({ moeda, setMoeda }) {
  const aplicarCupom = () => {}
  return (
    <aside>
      <select value={moeda} onChange={e => setMoeda(e.target.value)}>
        <option value="BRL">Real</option>
        <option value="USD">Dólar</option>
      </select>
      <input placeholder="Cupom" />
      <button onClick={aplicarCupom}>Aplicar cupom</button>
    </aside>
  )
}
