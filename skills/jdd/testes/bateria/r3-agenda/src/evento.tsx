export function Evento({ titulo, onApagar }) {
  return <div>{titulo} <button onClick={onApagar}>Apagar</button></div>
}
