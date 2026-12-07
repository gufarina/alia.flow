// um escutador só decide pelo botão clicado
document.addEventListener('click', async ev => {
  const t = ev.target.closest('button,[data-open]'); if (!t) return;
  if (t.dataset.v) { const v = t.dataset.v; $$('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v)); if (v === 'motion') carregarKits(); }
  if (t.dataset.kit) { kitSel = t.dataset.kit; carregarKits(); }
  if (t.id === 'atualizar') await carregarMarcas();
  if (t.id === 'gerar') await gerar();
});
