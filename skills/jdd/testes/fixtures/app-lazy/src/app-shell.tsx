import { lazy, Suspense, useState } from 'react';
import { Play, Users } from 'lucide-react';
import { OperacoesView } from './views/operacoes-view';
import { Header } from './header';

const EquipeView = lazy(() => import('./views/equipe-view'));
const AgendaView = lazy(() => import('./views/agenda-view'));

function ViewLoader() {
  return <div>carregando</div>;
}

const ABAS = [
  { id: 'operacoes', rotulo: 'Operações', icone: Play },
  { id: 'equipe', rotulo: 'Equipe', icone: Users },
  { id: 'agenda', rotulo: 'Agenda', icone: Play },
  { id: 'inicio', rotulo: 'Início', icone: Users },
];

export function AppShell() {
  const [view, setView] = useState('operacoes');
  return (
    <div>
      {ABAS.map((tab) => {
        const Icon = tab.icone;
        return <button key={tab.id} onClick={() => setView(tab.id)}><Icon /></button>;
      })}
      {view === 'inicio' && (
        <Header />
      )}
      {view === 'inicio' && (
        <main>
          <section>
            <h1>Bem-vindo</h1>
          </section>
        </main>
      )}
      {view === 'operacoes' && (
        <div className="view-enter">
          <OperacoesView />
        </div>
      )}
      {view === 'equipe' && (
        <Suspense fallback={<ViewLoader />}>
          <EquipeView />
        </Suspense>
      )}
      {view === 'agenda' && (
        <Suspense fallback={<ViewLoader />}>
          <Play />
          <AgendaView />
        </Suspense>
      )}
    </div>
  );
}
