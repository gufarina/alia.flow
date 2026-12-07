const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
function irPara(v) {
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
}
let unidade = 'centro', dia = '';
$$('.nav').forEach(b => b.onclick = () => irPara(b.dataset.v));
$$('[data-unidade]').forEach(b => b.onclick = () => { unidade = b.dataset.unidade; listar(); });
$$('.dia').forEach(b => b.onclick = () => { dia = b.dataset.dia; irPara('aula'); });
$('#voltarAulas').onclick = () => { dia = ''; irPara('aulas'); };
$('#reservar').onclick = () => fetch('/api/reserva?u=' + unidade + '&d=' + dia, { method: 'POST' });
function listar() { fetch('/api/aulas?u=' + unidade); }
