import { Link, useNavigate } from 'react-router-dom'
export function Hoje() {
  const navigate = useNavigate()
  function handleNovo() {}
  return (
    <main>
      <button onClick={handleNovo}>Novo evento</button>
      <span className="link" onClick={() => navigate('/semana')}>Ver a semana</span>
      <Link to="/semana"><button>Abrir semana</button></Link>
    </main>
  )
}
