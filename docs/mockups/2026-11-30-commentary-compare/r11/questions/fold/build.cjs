/* The page "Folding the contents": VIEWS=folder DA_DATA=folder node build.cjs
   VIEWS is docs/mockups/2026-12-22-commentary-views on branch claude/blissful-curie-p286lm (its app.html draws the screens; its rail.cjs is
   the contents John chose on page 4b); serve the folder above it on port 8811 first. DA_DATA holds the site's DA/book-03.json, for Smith. */
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { chromium } = require('playwright');
const V = path.resolve(process.env.VIEWS), at = f => fs.readFileSync(path.join(__dirname, f), 'utf8'), BASE = process.env.BASE || 'http://localhost:8811/2026-12-22-commentary-views/app.html';
const opening = require(V + '/questions/opening.cjs'), { rail } = require(V + '/questions/rail.cjs'), FOLD = at('fold.js'), CSS = at('fold.css');
const LEC = '3.5', OPT = { A: ['few', 'Deeper parts closed'], B: ['all', 'Every part open'] };
const curl = s => s.replace(/(^|[\s(\[—])'/g, '$1‘').replace(/'/g, '’').replace(/(^|[\s(\[—])"/g, '$1“').replace(/"/g, '”');
const smith = () => { const t = JSON.parse(fs.readFileSync(path.join(process.env.DA_DATA, 'book-03.json'), 'utf8')).segments.map(s => s.english.text).reduce((a, x) => a + (a && !/\s$/.test(a) ? ' ' : '') + x, '');
  const one = k => { const i = t.indexOf(k); if (i < 0 || t.indexOf(k, i + 1) > 0) throw new Error('not once: ' + k); return i; };
  return t.slice(one('Thinking is different from perceiving'), one('But since when one thing has been set in motion')).trim().split(/\n+/).map(x => '<p>' + curl(x).replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</p>').join(''); };
(async () => {
  const b = await chromium.launch(), bad = [], live = {}, sm = smith();
  for (const dev of ['d', 'p']) for (const th of ['light', 'dark']) for (const [k, [start]] of Object.entries(OPT)) {
    const [w, h] = dev === 'p' ? [390, 844] : [1440, 900], c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: dev === 'p', hasTouch: dev === 'p' }), p = await c.newPage(), f = `${k.toLowerCase()}-${dev}${th === 'dark' ? 'k' : 'l'}`;
    p.on('pageerror', e => bad.push(f + ' ' + e.message));
    await p.goto(`${BASE}?theme=${th}&depth=face&near=names#lecture/${LEC}`); await p.waitForTimeout(700);
    await p.addStyleTag({ url: 'https://fonts.googleapis.com/css2?family=Oswald:wght@700&display=swap' });
    await p.addStyleTag({ content: CSS + '.nt h2{color:var(--ink)}.lh h1,main .lh h1{font:700 48px/.9 Oswald,sans-serif;letter-spacing:.005em;text-transform:uppercase;margin:8px 0 10px}@media(max-width:900px){.lh h1,main .lh h1{font-size:40px}}' });
    if (!(await p.evaluate(() => document.fonts.load('700 48px Oswald'))).length) bad.push(f + ' has no Oswald');
    await p.evaluate(s => { const w = document.querySelectorAll('.ar .wa'), c = [...document.querySelectorAll('.ar .hh .cite')].find(x => x.textContent === 'Wallace (1882)'); if (w.length !== 1 || !c) throw new Error('the English is not where it was: ' + w.length); w[0].innerHTML = s; c.textContent = 'Smith (1931)'; }, sm);
    await p.evaluate(opening.face('aligned') + ';' + rail('lec'));
    if (!live[dev]) live[dev] = await p.evaluate(() => { const c = document.querySelector('.side .cur').cloneNode(true); c.removeAttribute('id'); c.querySelectorAll('a').forEach(a => a.setAttribute('href', '#')); return c.outerHTML; });
    const n = await p.evaluate(`${FOLD};{const f=fold(document.querySelector('.side .cur'),{start:'${start}'});[f.shown().length,f.rows.length]}`); console.log(f, n.join(' of '));
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400); await p.screenshot({ path: path.join(__dirname, f + '.png') }); await c.close(); }
  await b.close();
  execFileSync('python3', ['-I', '-c', `import sys,glob,os
from PIL import Image
for f in glob.glob(sys.argv[1]+'/[ab]-[dp][lk].png'):
    Image.open(f).convert('RGB').save(f[:-3]+'webp',quality=82,method=4); os.unlink(f)`, __dirname]);
  const say = { A: 'The list starts with as many levels open as fit in about ten lines. The parts around your place open as you read. A short list starts whole.', B: 'This is what you chose on question 3. You close what you do not want.' };
  const block = Object.entries(OPT).map(([k, [, name]]) => `<section data-o="${k}"${k === 'B' ? ' data-off' : ''}><h3>${k}. ${name}</h3><p>${say[k]}</p><div class="lv dk1">${live.d}</div><div class="lv ph1">${live.p}</div><button type="button" class="again">Start ${k} again</button></section>`).join('\n');
  const tryit = `<h2>Try it</h2><p>Tap a heading to make it your place in the lecture.</p><div class="lvt" role="group" aria-label="Which list"><button type="button" data-o="A" aria-pressed="true">A</button><button type="button" data-o="B" aria-pressed="false">B</button></div><div class="lvs">${block}</div>\n<h2>Whole screens</h2>\n`;
  const names = Object.fromEntries(Object.entries(OPT).map(([k, [, n]]) => [k, n]));
  const pics = [['Desktop', 'd', 1440, 900], ['Phone', 'p', 390, 844]].map(([head, dev, w, h]) => `<h2>${head}</h2><div class="g ${dev}">` + Object.entries(names).map(([k, l]) => `<figure><figcaption>${k}. ${l}</figcaption><button type="button" class="z" data-w="" data-v="${dev}" data-l="${k}" aria-label="Enlarge ${k}, ${head}"><img src="${k.toLowerCase()}-${dev}l.webp" width="${w}" height="${h}" alt="${head}, ${k}: ${l}"></button></figure>`).join('') + '</div>').join('');
  const js = `<script>\n${FOLD}{
const secs = [...document.querySelectorAll('.lvs section')], tabs = [...document.querySelectorAll('.lvt button')];
for (const s of secs) { const k = s.dataset.o, fs = [...s.querySelectorAll('.cur')].map((c, i) => fold(c, { start: k === 'A' ? 'few' : 'all', key: 'fold-' + k + i }));
  s.addEventListener('click', e => { const a = e.target.closest('.lv a'); if (!a) return; e.preventDefault(); if (a.dataset.id) fs.forEach(f => f.read(a.dataset.id)); });
  s.querySelector('.again').addEventListener('click', () => fs.forEach(f => f.reset())); }
for (const t of tabs) t.addEventListener('click', () => { for (const s of secs) s.toggleAttribute('data-off', s.dataset.o !== t.dataset.o); for (const x of tabs) x.setAttribute('aria-pressed', x === t); });
}\n</script>\n`;
  const fill = { title: 'Folding the contents', question: 'Should the contents start with the deeper parts closed, or with every part open?', note: '', screens: pics, rec: 'I recommend A: you see the plan of the lecture at once, and everything else is one tap away.', num: 'fold', n: '2', pw: '860', names: JSON.stringify(names),
    choices: Object.keys(names).map(k => `<button type="button" id="c${k}" data-k="${k}" aria-pressed="false">Choose ${k}</button>`).join(''),
    search: 'One design question about the contents list of a commentary reader: start with the deeper parts of a lecture closed, or with every part open. Two working lists to try, whole screens for A and B, on a desktop and a phone, light and dark; buttons save the choice. A plain decision page or two-way poll.' };
  let page = fs.readFileSync(path.join(__dirname, '../screens.html'), 'utf8');
  for (const [k, v] of Object.entries(fill)) page = page.replaceAll('{{' + k + '}}', () => v);
  const put = (a, z) => { if (page.split(a).length !== 2) throw new Error('not once: ' + a); page = page.replace(a, () => z); };
  put('<p>Tap a picture to enlarge it.', '<p>The example is Book III, lect. 5, which has 21 parts. In both, an arrow opens or closes a part, and what you open or close is remembered.</p>\n' + tryit + '<p>Tap a picture to enlarge it.');
  put('</style>', at('live.css') + CSS + '</style>'); put('</main>\n', '</main>\n' + js);
  put('desk && w > W ? w * .205 : 0', '0');   // the contents stand at the left edge
  if (page.includes('{{')) bad.push('a blank is not filled'); fs.writeFileSync(path.join(__dirname, 'index.html'), page);
  bad.forEach(x => console.log('FAIL', x)); process.exit(bad.length ? 1 : 0);
})();
