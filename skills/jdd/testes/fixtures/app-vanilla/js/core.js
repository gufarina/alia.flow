// estado do app e escolha do cliente no menu
let cliSel = '*', kitSel = '', marcas = [];
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
async function carregarMarcas() {
  marcas = await (await fetch('/api/marcas')).json();
  $('#cliSel').innerHTML = marcas.map(k => `<option value="${k.id}">${k.nome}</option>`).join('');
}
document.addEventListener('change', e => {
  if (e.target.id === 'cliSel') { cliSel = e.target.value; if (cliSel !== '*') kitSel = cliSel; pintar(); }
});
function pintar() { $$('.view').forEach(v => v.classList.toggle('on', v.id === 'v-painel')); }
