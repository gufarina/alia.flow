// tela Motion: lista as marcas de novo para escolher
function carregarKits() {
  $('#moKits').innerHTML = marcas.map(k => `<button class="opt" data-kit="${k.id}">${k.nome}</button>`).join('');
}
async function gerar() {
  await fetch('/api/motion/' + kitSel, { method: 'POST' });
}
