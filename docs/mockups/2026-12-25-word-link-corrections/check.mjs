// node check.mjs <built page> <folder for pictures and rows.json>: both sides, phone and computer, light and dark.
import { createRequire } from 'module';
import { writeFileSync } from 'fs';
const { chromium } = createRequire(process.env.PW_FROM || '/opt/x.js')('playwright');
const [page, S] = process.argv.slice(2);
const b = await chromium.launch(); let bad = 0;
const setups = [['phone', 390, 760, true], ['desk', 1280, 800, false]].flatMap(([n, w, h, t]) => ['light', 'dark'].map(c => [n + '-' + c, w, h, t, c]));
await Promise.all(setups.map(async ([name, width, height, touch, colorScheme]) => {
  const c = await b.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, colorScheme });
  const p = await c.newPage(); p.setDefaultTimeout(5000); const errs = [], net = [];
  const ok = (n, v, x = '') => { if (!v) bad++; console.log(`${v ? 'ok  ' : 'FAIL'} ${name}: ${n}${v ? '' : ' ' + JSON.stringify(x)}`); };
  p.on('pageerror', e => errs.push(e.message)); p.on('request', r => { if (!/^(file|data):/.test(r.url())) net.push(r.url()); });
  await p.goto('file://' + page);
  const press = l => touch ? l.tap() : l.click();
  const lit = () => p.evaluate(() => [...document.querySelectorAll('#english [data-m]')].map(e => e.textContent + ':' + e.dataset.m).join(' '));
  const small = sel => p.evaluate(s => [...document.querySelectorAll(s)].filter(e => e.offsetParent && !e.closest('[hidden]')).map(e => [(e.textContent || e.id).slice(0, 20), ...['width', 'height'].map(k => Math.round(((e.matches('input') && e.closest('label')) || e).getBoundingClientRect()[k]))]).filter(x => x[1] < 44 || x[2] < 44), sel);
  const wide = () => p.evaluate(() => document.documentElement.scrollWidth <= innerWidth);
  const shot = n => p.screenshot({ path: `${S}/${name}-${n}.png` });
  const tok = p.locator('#greek .w').nth(3);
  // today's behaviour
  await press(tok); ok('first tap lights', await lit() === 'virtue:lit or:lit excellence:lit', await lit()); ok('no dictionary yet', !await p.locator('dialog[open]').count()); await shot('1-lit');
  await press(tok); ok('second tap opens dictionary', /dictionary opens/.test(await p.locator('dialog').innerText()));
  await p.keyboard.press('Escape'); if (!touch) await p.mouse.move(2, height - 2); await p.waitForTimeout(150); await p.keyboard.press('Escape'); ok('Esc puts the light out', await lit() === '');
  await press(p.locator('#english .w', { hasText: 'choice' })); ok('English word lights its unit', await lit() === 'involving:loose choice:lit', await lit());
  ok('page not wide', await wide());
  // a correction
  await press(tok.page().locator('#greek .w').nth(4)); await press(p.locator('#chip'));
  ok('send off until something changes', await p.locator('.panel .btn.pri').isDisabled());
  ok('targets in the panel', !(await small('.panel button, .panel input')).length, await small('.panel button, .panel input'));
  const w = t => p.locator('.pick button', { hasText: new RegExp('^' + t) }).first();
  await press(p.locator('.marks label', { hasText: 'Loose' })); await press(w('characteristic')); ok('mark changes', await w('characteristic').getAttribute('aria-label') === 'characteristic, Loose');
  await press(w('characteristic')); ok('second tap takes it off', /No link/.test(await w('characteristic').getAttribute('aria-label')));
  await press(p.locator('.panel .btn', { hasText: 'Undo' })); await press(p.locator('.panel .lk', { hasText: 'reason' })); await p.locator('#reason').fill('<img src=x onerror=alert(1)> x'); await shot('2-correct');
  await press(p.locator('.panel .btn.pri')); ok('thanked', /Thank you/.test(await p.locator('dialog').innerText()));
  const sent = JSON.parse(await p.locator('.panel pre').textContent()); ok('packet', sent.after.loose[0][1] === 'characteristic' && sent.greek[0][0] === '1106b36.4' && sent.links.length === 12, sent); await shot('3-sent');
  await press(p.locator('.panel .btn.pri')); ok('page unchanged after sending', !await p.locator('dialog[open]').count());
  await p.locator('#down').check(); await press(tok); if (!await p.locator('#chip').isVisible()) await press(tok); await press(p.locator('#chip')); await press(w('or')); await press(p.locator('.panel .btn.pri')); ok('service down is said', /Not sent yet/.test(await p.locator('dialog').innerText())); await p.keyboard.press('Escape');
  // keyboard only
  if (!touch) {
    await p.keyboard.press('Escape'); await p.locator('#greek .w').nth(5).focus(); await p.keyboard.press('Enter'); await p.keyboard.press('Tab'); ok('Tab reaches the button', await p.evaluate(() => document.activeElement.id) === 'chip');
    await p.keyboard.press('Enter'); await p.keyboard.press('ArrowRight'); await p.keyboard.press('Space'); ok('arrows and Space mark a word', /and|choice/.test(await p.locator('.panel .sum').innerText()), await p.locator('.panel .sum').innerText());
    await p.keyboard.press('ArrowDown'); ok('down moves a line', await p.evaluate(() => document.activeElement.closest('.pick') !== null)); await p.keyboard.press('Escape'); await p.waitForTimeout(150); ok('focus returns to the word', await p.evaluate(() => document.activeElement.textContent) === 'προαιρετική');
  }
  // review
  await p.locator('.mock a').nth(1).click(); const count = () => p.locator('#count').innerText(); ok('mine is in the queue', /^6 words waiting, 12/.test(await count()), await count());
  ok('targets in review', !(await small('#review-view button, #review-view input, #review-view summary')).length, await small('#review-view button, #review-view input, #review-view summary')); ok('review not wide', await wide()); await shot('4-review');
  await press(p.locator('#accept')); ok('move is offered', await p.locator('#take').isChecked()); await shot('5-move');
  await press(p.locator('#accept')); await press(p.locator('#skip')); await press(p.locator('#accept')); await press(p.locator('#reject'));
  ok('markup stays text', /<img src=x/.test(await p.locator('#card').innerText()) && !await p.locator('#card img').count(), await p.locator('#card').innerText());
  await press(p.locator('#accept')); if (touch) await press(p.locator('#log .lk').first()); else await p.keyboard.press('u'); ok('undo brings one back', /^2 words/.test(await count()), await count());
  await press(p.locator('#accept')); await press(p.locator('#accept')); ok('queue empties', /Nothing/.test(await count()), await count());
  const text = await p.locator('#log pre').textContent(); writeFileSync(`${S}/rows-${name}.json`, `[${text}]`); ok('six rows', JSON.parse(`[${text}]`).length === 6, text); await shot('6-rows');
  await p.locator('.mock a').first().click(); await press(tok); ok('accepted marks show', await lit() === 'virtue:lit or:loose excellence:loose', await lit());
  ok('nothing asked of the network', !net.length, net); ok('no errors', !errs.length, errs); await c.close();
}));
await b.close(); console.log(bad ? bad + ' FAILED' : 'all passed'); process.exitCode = bad ? 1 : 0;
