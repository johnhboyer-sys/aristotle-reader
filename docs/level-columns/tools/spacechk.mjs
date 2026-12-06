import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  await p.addInitScript(() => localStorage.setItem('reader-view', 'both'));
  await p.goto('http://127.0.0.1:4391/Pol/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  await p.evaluate(() => scrollTo(0, 3000)); await p.waitForTimeout(800);
  const before = await p.evaluate(() => { const t = [...document.querySelectorAll('.reader-body .b-gc .tok')].find(t => { const r = t.getBoundingClientRect(); return r.top > 350 && r.top < 450; }); t.id ||= 'kb-tok'; t.focus(); return { id: t.id, top: t.getBoundingClientRect().top }; });
  for (const key of ['Space', 'Enter']) {
    if (key === 'Enter') { await p.keyboard.press('Escape'); await p.waitForTimeout(800); await p.evaluate(id => document.getElementById(id).focus(), before.id); }
    const t0 = await p.evaluate(id => document.getElementById(id).getBoundingClientRect().top, before.id);
    await p.keyboard.press(key); await p.waitForTimeout(1000);
    const r = await p.evaluate(id => ({ top: document.getElementById(id).getBoundingClientRect().top, open: !!document.querySelector('.word-open, .b-word, [class*="word-panel"]') }), before.id);
    console.log(E, key, 'panel', r.open, 'word top', Math.round(t0), '->', Math.round(r.top));
  }
  await b.close();
}
