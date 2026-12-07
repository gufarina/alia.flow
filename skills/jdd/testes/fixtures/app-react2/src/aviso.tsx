export function Aviso() {
  const [ok, setOk] = useState(false)
  return <button onClick={() => setOk(true)}>Aceito</button>
}
