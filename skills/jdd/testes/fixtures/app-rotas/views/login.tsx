import { useNavigate } from 'react-router-dom';
export default function Login() {
  const navigate = useNavigate();
  const slug = 'casa';
  return <button onClick={() => navigate(`/${slug}/painel`)}>Entrar</button>;
}
