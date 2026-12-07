const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function irPara(v) {
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
}
function abrirLivro(id) { irPara('emprestimos'); }
$$('.nav').forEach(b => b.addEventListener('click', () => irPara(b.dataset.v)));
$$('.livro').forEach(b => b.addEventListener('click', () => abrirLivro(b.dataset.id)));
$('#exportar').onclick = () => {};
