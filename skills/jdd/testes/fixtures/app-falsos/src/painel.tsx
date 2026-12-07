import React from 'react';
import * as Dropdown from '@radix-ui/react-dropdown-menu';

const Caixa: React.FC<{
  onChange: (v: string) => void;
}> = ({ onChange }) => {
  return (
    <textarea onChange={(e) => { onChange(e.target.value); e.target.style.height = 'auto'; }} />
  );
};

export const ResumoTab = ({ nome }: { nome: string }) => <div>{nome}</div>;

export function Tela() {
  const [texto, setTexto] = React.useState('');
  const Perfil = (
    <button type="button">Conta</button>
  );
  return (
    <div>
      <Dropdown.Trigger asChild>{Perfil}</Dropdown.Trigger>
      <a href="/perfil"><button aria-label="Abrir perfil">ir</button></a>
      <div data-swapy-handle role="button" tabIndex={0}>Arrastar</div>
      <ResumoTab nome="x" />
      <Caixa onChange={(v) => setTexto(v)} />
      <p>{texto}</p>
    </div>
  );
}
