const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const dir = __dirname;
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0].split('#')[0].replace(/^\/$/, '/index.html')); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('Content-Type', (f.endsWith('.json') ? 'application/json' : 'text/html') + '; charset=utf-8'); r.end(fs.readFileSync(f)); }).listen(8763);
(async () => {
  const b = await chromium.launch(); const errs = [];
  for (const [name, vp, hash] of [['outline-desk', {width: 1440, height: 900}, ''], ['deep-desk', {width: 1440, height: 900}, '#II-2-2-2-1-2-1-2-1-2-2-2'], ['deep-phone', {width: 390, height: 844}, '#II-2-2-2-1-2-1-2-1-2-2-2']]) {
    const p = await b.newPage({viewport: vp}); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.goto('http://localhost:8763/' + hash); await p.waitForTimeout(800); await p.screenshot({path: `${dir}/${name}.png`}); await p.close();
  }
  console.log(errs.length ? errs : 'no errors'); await b.close(); srv.close();
})();
