export default function EquipeView({ pessoas = [] }: { pessoas?: string[] }) {
  if (pessoas.length === 0) return <p>Nenhuma pessoa</p>;
  return <ul>{pessoas.map((p) => <li key={p}>{p}</li>)}</ul>;
}
