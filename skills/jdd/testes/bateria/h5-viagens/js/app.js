const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function irPara(v) {
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
}
function escolher(c) { $('#destino').value = c; }
$$('button.nav').forEach(b => b.onclick = () => irPara(b.dataset.v));
addEventListener('hashchange', () => irPara(location.hash.slice(1) || 'busca'));
$('#buscar').onclick = () => fetch('/api/voos?d=' + $('#destino').value);
$('#limpar').addEventListener('click', function () {});
