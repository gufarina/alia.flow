const $ = s => document.querySelector(s);
function irPara(v) {
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
}
const ACT = {
  ir(b) { irPara(b.dataset.alvo); },
  favoritar(b) { b.classList.add('on'); localStorage.setItem('fav', '1'); }
};
document.addEventListener('click', e => {
  const a = e.target.closest('[data-act]'); if (a && ACT[a.dataset.act]) ACT[a.dataset.act](a);
});
function avaliar() {}
$('#formBusca').onsubmit = e => { e.preventDefault(); fetch('/api/busca?q=' + e.target.q.value); };
