import React, { Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { lazyWithReload } from '../src/util';
import { Protected } from './protected';
import { AppLayout } from '../layout/app-layout';

const Login = lazyWithReload(() => import('../views/login'));
const Painel = lazyWithReload(() => import('../views/painel'));
const Tarefas = lazyWithReload(() => import('../views/tarefas'));
const Ranking = lazyWithReload(() => import('../views/ranking'));

function LoadingScreen() {
  return <div>carregando</div>;
}

export function AppRoutes() {
  return (
    <Routes>
      <Route
        path="login"
        element={
          <Suspense fallback={<LoadingScreen />}>
            <Login />
          </Suspense>
        }
      />
      <Route
        path="painel"
        element={
          <Protected>
            <AppLayout>
              <Painel />
            </AppLayout>
          </Protected>
        }
      />
      <Route path="gestao/tarefas" element={<Protected><AppLayout><Tarefas /></AppLayout></Protected>} />
      <Route path="ranking" element={<Protected><Ranking /></Protected>} />
      <Route path="*" element={<Navigate to="painel" replace />} />
    </Routes>
  );
}
