import { useCallback, useState } from 'react'
import { Button } from './button'
import { Medidor } from './medidor'

type Props = { onFechar: () => void }

export function Ajustes({ onFechar }: Props) {
  const [nome, setNome] = useState('')
  const [modo, setModo] = useState<Modo>('claro')
  const salvar = useCallback(() => { setNome(nome.trim()) }, [nome])
  return (
    <section className="ajustes">
      <input value={nome} onChange={e => setNome(e.target.value)} />
      <Button onClick={salvar}>Salvar</Button>
      <Button onClick={onFechar}>Fechar</Button>
      <Button onClick={() => setModo('escuro')}>Escuro</Button>
      <Button>Exportar</Button>
      <Button disabled>Seu plano</Button>
      <Medidor total={3} onClick={() => {}} />
      <div className="painel" onClick={e => e.stopPropagation()}>{modo}</div>
    </section>
  )
}
