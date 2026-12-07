import { useNavigate } from 'react-router-dom';
const MENU = [
  { path: '/gestao/tarefas', rotulo: 'Tarefas' },
  { path: '/ranking', rotulo: 'Ranking' },
];
export function AppLayout({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const slug = 'casa';
  return (
    <div>
      <nav>{MENU.map((m) => <a key={m.path} onClick={() => navigate(`/${slug}${m.path}`)}>{m.rotulo}</a>)}</nav>
      {children}
    </div>
  );
}
