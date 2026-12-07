const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const PAGES = {}, DB = { aba: '' };
function go(h){ if (location.hash === h) route(); else location.hash = h }
function route(){ const p = location.hash.replace(/^#\/?/, '') || 'inicio'; const fn = PAGES[p] || PAGES.inicio; $('#main').innerHTML = fn(); }
PAGES.inicio = () => `<button data-act="limpar">Limpar</button>
<a href="#/perfil">Perfil</a>`;
PAGES.perfil = () => `<div class="av-pick" id="obAv"><button data-av="gato">gato</button></div>
<div class="keypad"><button>1</button></div>
<textarea>${JSON.stringify(DB)}</textarea>`;
const ACT = {
  toggleSb(){ DB.aba = DB.aba ? '' : 'sb'; },
  limpar(){ $('#nome').value = ''; }
};
document.addEventListener('click', e => {
  const a = e.target.closest('[data-act]'); if (a && ACT[a.dataset.act]) { ACT[a.dataset.act](a, e); }
});
$$('.keypad button').forEach(b => b.onclick = () => { DB.aba = b.textContent; });
$$('#obAv button').forEach(b => b.onclick = () => { $$('#obAv button').forEach(x => x.classList.toggle('on', x === b)); });
function salvarAvatar(){ const b = $('#obAv button.on'); if (b) DB.av = b.dataset.av; }
$('#btnSb').onclick = ACT.toggleSb;
$('#btnSalvar').onclick = () => go('#/perfil');
addEventListener('hashchange', route);
