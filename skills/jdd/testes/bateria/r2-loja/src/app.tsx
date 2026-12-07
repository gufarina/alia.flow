import { useState, useEffect } from 'react'
import { Cabecalho } from './cabecalho'
import { Catalogo } from './catalogo'
import { Produto } from './produto'
import { Carrinho } from './carrinho'
export function App() {
  const [view, setView] = useState('catalogo')
  const [moeda, setMoeda] = useState('BRL')
  const [filtro, setFiltro] = useState('')
  const [aviso, setAviso] = useState(true)
  useEffect(() => {
    const tecla = (e) => { if (e.key === 'Escape') setAviso(false) }
    window.addEventListener('keydown', tecla)
    return () => window.removeEventListener('keydown', tecla)
  }, [])
  return (
    <div>
      <Cabecalho moeda={moeda} setMoeda={setMoeda} setView={setView} />
      {view === 'catalogo' && <Catalogo filtro={filtro} setFiltro={setFiltro} setView={setView} />}
      {view === 'produto' && <Produto setView={setView} setFiltro={setFiltro} />}
      {view === 'carrinho' && <Carrinho moeda={moeda} setMoeda={setMoeda} />}
      {aviso && <div className="fundo" onClick={() => setAviso(false)}><p>Frete grátis hoje</p></div>}
    </div>
  )
}
