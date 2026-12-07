import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import { Hoje } from './hoje'
import { Semana } from './semana'
import { Arquivo } from './arquivo'
export function App() {
  return (
    <BrowserRouter>
      <nav>
        <Link to="/">Hoje</Link>
        <Link to="/semana">Semana</Link>
      </nav>
      <Routes>
        <Route path="/" element={<Hoje />} />
        <Route path="/semana" element={<Semana />} />
        <Route path="/arquivo" element={<Arquivo />} />
      </Routes>
    </BrowserRouter>
  )
}
