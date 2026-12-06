// The live work page, one option per hash (mock-up, 2026-12-05): wk-none | wk-list | wk-start | wk-fact
{
const V = location.hash.slice(1) || 'wk-none';
const ostwald = [...document.querySelectorAll('.b-edition-row')].find(a => /Ostwald/.test(a.textContent));
if (V === 'wk-list' && ostwald) ostwald.firstElementChild.insertAdjacentHTML('beforeend', '<small class="wl-w wl-spot">words linked</small>');
if (V === 'wk-link' && ostwald) {         // round 2: the note beside the name opens the explainer; the rest of the row still opens the reader.
  // (John 20:13: not below the name.) The row is itself a link, so the note is a span that takes the click.
  ostwald.firstElementChild.insertAdjacentHTML('beforeend', '<span class="wl-w wl-wl wl-spot" role="link" tabindex="0">word links</span>');
  const n = ostwald.querySelector('.wl-wl'), go = ev => { ev.preventDefault(); ev.stopPropagation(); location.href = 'about.html'; };
  n.addEventListener('click', go); n.addEventListener('keydown', ev => { if (ev.key === 'Enter') go(ev); });
}
if (V === 'wk-start') { const p = document.querySelector('.b-reading-mode'); if (p) { p.textContent = 'Greek and English · Ostwald · words linked (experimental)'; p.classList.add('wl-spot'); } }
if (V === 'wk-fact') {
  const dd = document.querySelector('.b-facts dd');
  if (dd) dd.insertAdjacentHTML('afterend', '<dt class="wl-spot">Words linked</dt><dd class="wl-spot">Ostwald (experimental)</dd>');
}
document.querySelectorAll('[data-books-open]').forEach(b => b.addEventListener('click', () => document.querySelectorAll('details.b-bk').forEach(d => d.open = true)));
}
