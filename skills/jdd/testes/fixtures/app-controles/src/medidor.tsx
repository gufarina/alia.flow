type Props = { total: number; onClick: () => void }

export function Medidor({ total, onClick }: Props) {
  return <div role="button" className="medidor" onClick={onClick}>{total}</div>
}
