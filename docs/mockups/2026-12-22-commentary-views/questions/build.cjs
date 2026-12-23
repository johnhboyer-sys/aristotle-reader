/* One page per question. node questions/build.cjs OUT [1 2 2b 4 4b 5 en]   (en needs DA_DATA, see english.cjs)
   Takes the pictures from ../app.html, served at BASE, and writes OUT/q1 … OUT/q5, each a page and its pictures. */
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { chromium } = require('playwright');
const [OUT, ...only] = process.argv.slice(2), BASE = process.env.BASE || 'http://localhost:8811/2026-12-22-commentary-views/app.html';
const opening = require('./opening.cjs'), { rail: tabs } = require('./rail.cjs'), english = require('./english.cjs');
const P = [390, 844], D = [1440, 900];
/* small changes to the mock-up that only a picture needs */
const noBarLink = `document.querySelector('#allc')?.remove()`;
const chapLink = noBarLink + `;document.querySelector('#ch-1\\\\.1 .h').insertAdjacentHTML('beforeend','<a class="cm" href="#chapter/1.1">Commentary</a>')`;
/* a tap on "Commentary": the panel the red numbers open, with a row for each commentator who has something on the chapter */
const drawer = `{const id='1.1',ls=DA.lectures.filter(l=>l.ch.some(x=>x[0]===id)),h=document.querySelector('#ch-1\\\\.1 .h'),a=h.querySelector('.cm').getBoundingClientRect(),p=document.createElement('div'),s=document.createElement('div');
const mine=w=>NOTES.filter(n=>n.by===w),has=['themistius','philoponus','simplicius','aquinas','sophonias'].filter(w=>w==='aquinas'?ls.length:id==='1.1'&&mine(w).length);
const what=w=>w==='aquinas'?(ls.length>1?'Lectures '+ls[0].l+'–'+ls[ls.length-1].l:'Lecture '+ls[0].l):mine(w).length+' '+(mine(w)[0].lemma?'notes':'parts')+', to 403a2';
p.className='pop';p.innerHTML='<div class="t"><span class="bk">I.1 · '+h.querySelector('.bk').textContent.split(' · ')[1]+'</span><button class="ib" aria-label="Close"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15" stroke="currentColor" stroke-width="1.7"/></svg></button></div>'+has.map(w=>'<a href="#" data-pick="'+w+'">'+DA.by.find(b=>b.id===w).name+'<span style="grid-column:2;grid-row:1">'+what(w)+'</span></a>').join('');
s.className='shade on1';document.body.append(p,s);if(innerWidth>900){p.style.left=a.left+'px';p.style.top=a.bottom+scrollY+6+'px'}}`;
const tapA1 = `document.querySelector('button.mk').click();document.activeElement.blur()`;
const all = `document.querySelectorAll('[data-who=sophonias]').forEach(b=>{const a=b.cloneNode();a.removeAttribute('data-who');a.className='';a.setAttribute('aria-pressed','false');a.textContent='All';b.after(a)});document.querySelectorAll('.foot button').forEach(b=>b.style.fontSize='13px')`;
const open = `document.querySelector('[data-ro]:nth-of-type(1)');[...document.querySelectorAll('[data-ro]')].find(b=>b.textContent.startsWith('Philoponus')).click();document.activeElement.blur()`;
/* the desktop page at the width of a phone, so its headings can be read at their own size */
const narrow = `document.querySelector('[data-lang=orig]').click();document.activeElement.blur();const c=document.createElement('style');c.textContent='.side,.hd{display:none!important}.main{flex:none!important;width:390px!important;padding:0 14px 0 52px!important}.ar{margin:0 -14px 0 -52px!important;padding:0 14px 0 52px!important}';document.head.append(c)`;
const shot = (hash, q = '', js = '', o = {}) => ({ hash, q, js, ...o });
const reader = (q, js) => shot('reader/1.1', q, js), rail = near => ({ near, hash: 'lecture/2.16', q: 'depth=face&near=' + near, js: near === 'group' ? '' : whole, p: { vp: [1440, 1400], clip: [0, 60, 303, 1330] }, d: { vp: [1440, 1400] } });
/* the rail's list begins with a whole row */
const whole = `{const s=document.querySelector('.side'),t=s.querySelector('.top').getBoundingClientRect().bottom,x=[...s.querySelectorAll('#cur')][0],rows=[...x.parentElement.children].filter(e=>e.getBoundingClientRect().height>20&&e.getBoundingClientRect().top>=t-1);if(rows[0]&&rows[0]!==x)s.scrollTop+=rows[0].getBoundingClientRect().top-t-2}`;
const heads = d => ({ hash: 'lecture/2.16', q: 'near=names&depth=' + d, js: '', p: { vp: [1024, 1500], js: narrow, part: '.ar' }, d: { vp: [1440, 1250], clip: [304, 190, 1136, 1060] } });
const start = (lec, v) => ({ hash: 'lecture/' + lec, q: 'depth=face&near=group', js: (lec === '3.7' ? opening.parts37 + ';' : '') + opening.face(v), d: { clip: [304, 60, 1136, 780] } });
const tab = (lec, t) => ({ hash: 'lecture/' + lec, q: 'depth=face&near=' + (t === 'lec' ? 'names' : 'group'), js: opening.face('aligned') + ';' + tabs(t), d: { vp: [1440, 1160] } });
/* on a phone the rail stays shut, so the English can be seen */
const beside = who => { const s = tab('1.1', 'lec'), js = rest => () => (who === 'smith' ? english.smith() + ';' : '') + rest; return { ...s, d: {}, p: { js: js(opening.face('aligned')) }, js: js(s.js) }; };
const Q = [
  { n: 1, t: 'Way in from the reader', q: 'How should a reader get from Aristotle’s text to the commentary?',
    rec: 'I recommend A. It is one link a chapter. A comment begins on 35 of the first 54 lines, so red numbers crowd the margin.',
    o: [['Link', '“Commentary” by the chapter number', [['', reader('way=head')], ['After a tap on “Commentary”', reader('way=head', drawer)], ['After a tap on Philoponus', shot('one/philoponus/402a1')]]],
        ['Margin', 'Red numbers where a comment begins', [['', reader('way=mark', noBarLink)], ['After a tap on a1', reader('way=mark', noBarLink + ';' + tapA1)]]],
        ['Both', 'The word and the red numbers', [['', reader('way=mark', chapLink)], ['After a tap on “Commentary”', reader('way=mark', chapLink + ';' + drawer)], ['After a tap on a1', reader('way=mark', chapLink + ';' + tapA1)]]]] },
  { n: 2, t: 'Heading levels in the text', q: 'How should the headings in the main text show their level on a laptop?',
    rec: 'I recommend B. Each kind of mark has its own typeface, so the level shows at a glance.',
    o: [['Size', 'One typeface, smaller at each level', [['', heads('size')]]],
        ['Typeface', 'Bold, then italic, then sans', [['', heads('face')]]],
        ['Typeface and path', 'The same, with the full path first', [['', heads('full')]]]] },
  { n: '2b', t: 'The opening of a lecture', q: 'When several headings begin on the same line, how should they be set?',
    rec: 'I recommend A. It reads straight down as one list, and every range stands in one place.',
    o: [['One list', ['The path and range above each heading', 'One under another, the ranges in a column'], [['', start('2.16', 'aligned')], ['The longest: seven headings at 429a10', start('3.7', 'aligned')]]],
        ['By typeface', ['The path and range beside each heading', 'Bold on the left, italic on the right'], [['', start('2.16', 'faces')], ['The longest: seven headings at 429a10', start('3.7', 'faces')]]]] },
  { n: 4, t: 'Neighbouring lectures in the rail', q: 'How much of the lectures before and after should the rail show?',
    rec: 'I recommend C. It shows where hearing stands among the five senses.',
    o: [['Titles', 'The titles of the other lectures', [['', rail('names')]]],
        ['One each way', 'One before and one after, with parts', [['', rail('step')]]],
        ['Whole group', 'Its whole group: the five senses', [['', rail('group')]]]] },
  { n: '4b', t: 'The rail by book and chapter', q: 'The rail has two tabs, both set out by Aristotle’s chapters. Which should be open first?',
    rec: 'I recommend A. It runs through every chapter of the book, and the lecture you are reading already shows its parts.',
    o: [['By lectures', 'Each chapter, and the lectures on it', [['', tab('2.16', 'lec')], ['One lecture on two chapters', tab('2.6', 'lec')]]],
        ['By division', 'Each chapter, and the parts that begin in it', [['', tab('2.16', 'div')], ['One lecture on two chapters', tab('2.6', 'div')]]]] },
  { n: 5, t: 'Comparing commentators', q: 'How should a reader compare the commentators on a passage?',
    rec: 'I recommend A. You read one commentator in full, and Aristotle stays in place when you change to another.',
    o: [['One at a time', 'A tap on a name changes the commentator', [['', shot('one/philoponus/402a4')], ['After a tap on Simplicius', shot('one/simplicius/402a4')]]],
        ['All under the text', 'Each one’s opening words under the passage', [['', shot('under/402a4')], ['After a tap on Philoponus', shot('under/402a4', '', open)]]],
        ['Both', 'One at a time, with “All” after the names', [['', shot('one/philoponus/402a4', '', all)], ['After a tap on All', shot('under/402a4')]]]] },
  { n: 'en', title: 'Smith or Wallace?', t: '', q: 'Which English of Aristotle should stand beside Aquinas?',
    facts: ['Smith (Oxford, 1931) is newer than Wallace (Cambridge, 1882). The site has both now and opens with Smith.', 'Wallace is out of copyright. Smith is too in Britain, and in the US from January 1, 2027 at the latest.'],
    rec: 'I recommend A. Smith keeps closer to the Greek, and his words for it (actuality, substance, impassible) are the ones in the English of Aquinas.',
    o: [['Smith', 'Oxford, 1931', [['', beside('smith')]]], ['Wallace', 'Cambridge, 1882', [['', beside('wallace')]]]], more: english.html },
].filter(q => !only.length || only.includes(String(q.n)));
const L = 'ABC', esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
(async () => {
  const b = await chromium.launch(), jobs = [], bad = [];
  for (const q of Q) { const dir = path.join(OUT, 'q' + q.n); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    q.o.forEach(([, , figs], i) => figs.forEach(([, s], k) => ['p', 'd'].forEach(dev => ['light', 'dark'].forEach(th => jobs.push({ s, dev, th, f: path.join(dir, `${L[i].toLowerCase()}${k + 1}-${dev}-${th}`) }))))); }
  const size = {};
  const run = async j => { const own = j.s[j.dev] || {}, [w, h] = own.vp || (j.dev === 'p' ? P : D), ph = w < 500;
    const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: j.dev === 'p' ? 3 : 2, isMobile: ph, hasTouch: ph }), p = await c.newPage();
    p.on('pageerror', e => bad.push(j.f + ' ' + e.message));
    await p.goto(BASE + '?theme=' + j.th + (j.s.q ? '&' + j.s.q : '') + '#' + j.s.hash); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(900);
    // John's rulings of 2026-12-23: Greek lemmata are black (6); a lecture's heading is set like "BOOK I" on the site, .b-bk-t in its b.css (7)
    await p.addStyleTag({ url: 'https://fonts.googleapis.com/css2?family=Oswald:wght@700&display=swap' });
    await p.addStyleTag({ content: '.nt h2{color:var(--ink)}.lh h1,main .lh h1{font:700 48px/.9 Oswald,sans-serif;letter-spacing:.005em;text-transform:uppercase;margin:8px 0 10px}@media(max-width:900px){.lh h1,main .lh h1{font-size:40px}}' });
    if (!(await p.evaluate(() => document.fonts.load('700 48px Oswald'))).length) bad.push(j.f + ' has no Oswald');
    let js = own.js || j.s.js; if (typeof js === 'function') js = js(); if (js) { await p.evaluate(js); await p.waitForTimeout(500); }
    if (await p.evaluate(() => document.body.dataset.ok) !== j.s.hash) bad.push(j.f + ' is not the page asked for');
    let clip = own.clip && { x: own.clip[0], y: own.clip[1], width: own.clip[2], height: own.clip[3] };
    if (own.part) { await p.evaluate(() => scrollTo(0, 0)); const r = await p.locator(own.part).first().boundingBox(); clip = { x: r.x, y: r.y, width: 390, height: 1240 }; }
    await p.screenshot({ path: j.f + '.png', ...(clip ? { clip } : {}) }); size[j.f] = clip ? [clip.width, clip.height] : [w, h]; await c.close(); };
  const q = [...jobs]; await Promise.all(Array.from({ length: 6 }, async () => { while (q.length) await run(q.shift()); })); await b.close();
  execFileSync('python3', ['-I', '-c', `import sys
from PIL import Image
for f in sys.stdin.read().split():
    Image.open(f+'.png').convert('RGB').save(f+'.webp',quality=82,method=4)`], { input: jobs.map(j => j.f).join('\n') });
  jobs.forEach(j => fs.unlinkSync(j.f + '.png'));
  const tpl = fs.readFileSync(path.join(__dirname, 'page.html'), 'utf8');
  for (const q of Q) { const dir = path.join(OUT, 'q' + q.n), at = (i, k, d) => size[path.join(dir, `${L[i].toLowerCase()}${k + 1}-${d}-light`)];
    const figs = q.o.map(([name, what, fs1], i) => `<section class="opt" data-k="${L[i]}"${i ? ' hidden' : ''} aria-labelledby="h${L[i]}">
<h2 id="h${L[i]}"><b>${L[i]}</b> ${esc(name)}</h2><p${Array.isArray(what) ? ' class="dk"' : ''}>${esc([].concat(what).at(-1))}</p>
${fs1.map(([cap], k) => { const p = at(i, k, 'p'), d = at(i, k, 'd'); return `<figure>${cap ? `<figcaption>${esc(cap)}</figcaption>` : ''}${['p', 'd'].map(v => { const lap = v === 'd', z = lap ? d : p, own = Array.isArray(what) && !k ? `<span>${esc(what[+lap])}</span>` : '', alt = esc(`${name}: ${cap || [].concat(what).at(lap ? -1 : 0)}`).replace(/"/g, '&quot;'), im = `<img data-f="${L[i].toLowerCase()}${k + 1}" data-v="${v}" alt="${alt}${lap ? ', laptop' : ', phone'}" style="--r:${z.join('/')};--w:${z[0]}px">`;
      return `<div class="v${v}"><p class="on">${lap ? 'Laptop' : 'Phone'}${own}</p>${lap ? `<button class="big" aria-label="Enlarge: ${alt}">${im}</button>` : im}</div>`; }).join('')}</figure>`; }).join('\n')}
</section>`).join('\n');
    const T = q.title || `${q.n}. ${q.t}`;
    fs.writeFileSync(path.join(dir, 'index.html'), tpl.replaceAll('{{T}}', esc(T)).replaceAll('{{Q}}', esc(q.q)).replace('{{REC}}', esc(q.rec)).replace('{{FACTS}}', (q.facts || []).map(x => `<p class="ask">${esc(x)}</p>`).join('')).replace('{{MORE}}', () => q.more ? q.more() : '').replace('{{FIGS}}', figs)
      .replace('{{TABS}}', q.o.map(([name], i) => `<button data-t="${L[i]}" aria-pressed="${!i}" aria-label="${L[i]}, ${esc(name)}">${L[i]}</button>`).join('')).replace('{{NAMES}}', JSON.stringify(Object.fromEntries(q.o.map((o, i) => [L[i], o[0]]))))); }
  bad.forEach(x => console.log('FAIL', x)); console.log(jobs.length, 'pictures,', bad.length, 'faults'); process.exit(bad.length ? 1 : 0);
})();
