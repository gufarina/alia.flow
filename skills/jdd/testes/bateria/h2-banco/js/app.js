const $ = s => document.querySelector(s);
function irPara(v) {
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
}
let conta = 'cc', filtroMes = '';
function fecharModal() { $('#modal').hidden = true; }
document.addEventListener('keydown', e => { if (e.key === 'Escape') fecharModal(); });
document.addEventListener('click', e => {
  const t = e.target.closest('button'); if (!t) return;
  if (t.dataset.v) irPara(t.dataset.v);
  if (t.dataset.lanc) irPara('lancamento');
  if (t.id === 'enviarPix') fetch('/api/pix?conta=' + conta, { method: 'POST' });
});
$('#contaTopo').onchange = e => { conta = e.target.value; };
$('#contaPix').onchange = e => { conta = e.target.value; };
$('#mes').oninput = e => { filtroMes = e.target.value; carregar(); };
function carregar() { fetch('/api/extrato?conta=' + conta + '&mes=' + filtroMes); }
$('#voltarExtrato').onclick = () => { filtroMes = ''; $('#mes').value = ''; irPara('extrato'); };
