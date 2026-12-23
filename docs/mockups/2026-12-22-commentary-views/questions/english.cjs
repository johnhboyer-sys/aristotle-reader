/* Which English of Aristotle: the same passages in Smith (1931) and Wallace (1882), and lecture 1 of the reader with each.
   Both are read from the site's own De anima data (DA_DATA, a folder with book-01.json … book-03.json from https://aristotle-data.johnhboyer.com/DA/).
   Only the places where a passage or a part begins and ends are written here. */
const fs = require('fs'), path = require('path');
const curl = s => s.replace(/(^|[\s(\[—])'/g, '$1‘').replace(/'/g, '’').replace(/(^|[\s(\[—])"/g, '$1“').replace(/"/g, '”');
/* the site has a hyphen where Smith's 1931 page has a dash: each checked on the scan (archive.org, worksofaristotle03arisuoft) */
const DASH = [['solid-the latter', 'solid—the latter'], ['beset us-with', 'beset us—with']];
const P = [
  { t: 'The study of the soul', r: '402a1–7', b: 1, g: ['402a1', '', '402a7', 'τῶν ζῴων.'], s: ['Holding as we do', 'principle of animal life.'], w: ['The acquisition of knowledge', 'factor in animal existence.'] },
  { t: 'What the soul is', r: '412a19–b6', b: 2, g: ['412a19', 'ἀναγκαῖον', '412b6', 'ὀργανικοῦ.'], s: ['Hence the soul must be a substance', 'of a natural organized body.'], w: ['Thus then the soul must necessarily', 'of a natural organic body.'] },
  { t: 'Sound', r: '419b4–9', b: 2, g: ['419b4', 'ἔστι', '419b9', 'ἐνεργείᾳ)·'], s: ['Sound may mean either', 'and the organ of hearing.'], w: ['Sound may be regarded from', 'and the sense of hearing.'] },
  { t: 'What a sense is', r: '424a17–24', b: 2, g: ['424a17', '', '424a24', 'κατὰ τὸν λόγον.'], s: ['The following results applying', 'its constituents are combined.'], w: ['The general character of sense', 'relatively to its notion.'] },
  { t: 'Mind', r: '429a10–18', b: 3, g: ['429a10', '', '429a18', 'τὰ νοητά.'], s: ['Turning now to the part', 'as sense is to what is sensible.'], w: ['We must next discuss', 'towards the objects of perception.'] },
];
const PARTS = ['Holding as we do', 'The knowledge of the soul admittedly', 'Our aim is to grasp', 'To attain any assured', 'First, no doubt, it is', 'Further, if what exists is not', 'It seems not only useful'], END = 'be dialectical and futile.';
const load = () => { const dir = process.env.DA_DATA; if (!dir) throw new Error('DA_DATA: the folder with the site\'s book-01.json … book-03.json');
  return [1, 2, 3].map(b => { const seg = JSON.parse(fs.readFileSync(path.join(dir, `book-0${b}.json`), 'utf8')).segments, join = xs => xs.reduce((a, x) => a + (a && !/\s$/.test(a) ? ' ' : '') + x, '');
    return { g: seg.flatMap(s => s.greek.map(x => [s.column + x.n, x.text.normalize('NFC')])), s: join(seg.map(s => s.english.text)), w: join(seg.flatMap(s => s.ross.map(r => r.text))) }; }); };
const once = (t, k, from = 0) => { const i = t.indexOf(k.normalize('NFC'), from); if (i < 0) throw new Error('not found: ' + k); return i; };
const cut = (t, [a, z]) => { const i = once(t, a), j = once(t, z, i) + z.length; if (t.indexOf(a, i + 1) > 0) throw new Error('twice: ' + a); return DASH.reduce((x, [p, q]) => x.replace(p, q), t.slice(i, j)); };
const greek = (g, [a, w0, z, w1]) => { const i = g.findIndex(x => x[0] === a), j = g.findIndex(x => x[0] === z), r = g.slice(i, j + 1).map(x => [...x]); if (i < 0 || j < i) throw new Error('no line ' + a);
  r[r.length - 1][1] = r.at(-1)[1].slice(0, once(r.at(-1)[1], w1) + w1.length); if (w0) r[0][1] = r[0][1].slice(once(r[0][1], w0)); return r; };
const passages = () => { const B = load(); return P.map(p => ({ ...p, g: greek(B[p.b - 1].g, p.g), s: cut(B[p.b - 1].s, p.s), w: cut(B[p.b - 1].w, p.w) })); };
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'), paras = s => s.split(/\n+/).map(x => `<p>${esc(curl(x))}</p>`).join('');
const html = () => `<section class="same"><h2>The same passages in each</h2>${passages().map(p => `<article data-r="${p.r}"><h3>${p.t} <span>${p.r}</span></h3><div class="tri"><div class="gr" lang="grc">${p.g.map(([l, t], i) => `<p><b>${i && l.slice(0, 4) === p.g[i - 1][0].slice(0, 4) ? l.slice(3) : l}</b>${esc(curl(t))}</p>`).join('')}</div>
<div class="en" data-w="s"><h4>A. Smith, 1931</h4>${paras(p.s)}</div><div class="en" data-w="w"><h4>B. Wallace, 1882</h4>${paras(p.w)}</div></div></article>`).join('\n')}</section>`;
/* lecture 1 with Smith in place of Wallace, part by part */
const smith = () => { const t = load()[0].s, at = PARTS.map(k => once(t, k)).concat(once(t, END) + END.length), ps = PARTS.map((_, i) => paras(DASH.reduce((x, [p, q]) => x.replace(p, q), t.slice(at[i], at[i + 1]).trim())));
  if (at.some((x, i) => i && x <= at[i - 1])) throw new Error('parts out of order');
  return `{const ps=${JSON.stringify(ps)},ws=[...document.querySelectorAll('.ar .part .wa')];if(ws.length!==ps.length)throw new Error('parts '+ws.length);ws.forEach((w,i)=>w.innerHTML=ps[i]);const c=[...document.querySelectorAll('.ar .hh .cite')].find(x=>x.textContent==='Wallace (1882)');c.textContent='Smith (1931)'}`; };
module.exports = { html, smith, passages };
