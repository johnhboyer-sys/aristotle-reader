// A small WebDriver client for WebKitGTK. One driver, one MiniBrowser, one X screen each.
import { spawn } from 'node:child_process'; import { writeFileSync, mkdtempSync } from 'node:fs';
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export async function open(n, w, h) {
  const port = 5600 + n, disp = ':' + (90 + n), home = mkdtempSync(process.env.S + '/wk/home-');
  const x = spawn('Xvfb', [disp, '-screen', '0', '1600x1400x24', '-nolisten', 'tcp'], { stdio: 'ignore' }); await sleep(600);
  const d = spawn('WebKitWebDriver', ['-p', port], { stdio: 'ignore', env: { ...process.env, DISPLAY: disp, HOME: home, XDG_DATA_HOME: home + '/d', XDG_CACHE_HOME: home + '/c', XDG_CONFIG_HOME: home + '/f', XDG_RUNTIME_DIR: home, WEBKIT_DISABLE_COMPOSITING_MODE: process.env.NOCOMP ?? '', GDK_BACKEND: 'x11', LIBGL_ALWAYS_SOFTWARE: '1', no_proxy: '*', http_proxy: '', https_proxy: '', HTTP_PROXY: '', HTTPS_PROXY: '' } }); await sleep(600);
  const call = async (m, p, b) => { const r = await fetch(`http://127.0.0.1:${port}${p}`, { method: m, body: b === undefined ? undefined : JSON.stringify(b), headers: { 'content-type': 'application/json' } }); const j = await r.json(); if (j.value?.error) throw new Error(p + ' ' + j.value.error + ': ' + String(j.value.message).slice(0, 300)); return j.value; };
  const quit = () => { x.kill(); d.kill(); };
  let s; try { s = await call('POST', '/session', { capabilities: { alwaysMatch: { 'webkitgtk:browserOptions': { binary: '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser', args: ['--automation'] } } } }); } catch (e) { quit(); throw e; }
  const P = '/session/' + s.sessionId; const me = { caps: s.capabilities, call: (m, p, b) => call(m, P + p, b), quit: async () => { await call('DELETE', P).catch(() => {}); quit(); } };
  me.ex = (f, ...a) => me.call('POST', '/execute/sync', { script: `return (${f}).apply(null, arguments)`, args: a });
  me.exA = (f, ...a) => me.call('POST', '/execute/async', { script: `const cb=arguments[arguments.length-1];(${f}).apply(null,[...arguments].slice(0,-1)).then(cb,e=>cb({err:String(e&&e.stack||e)}))`, args: a });
  me.go = u => me.call('POST', '/url', { url: u });
  me.shot = async f => writeFileSync(f, Buffer.from(await me.call('GET', '/screenshot'), 'base64'));
  me.key = k => me.call('POST', '/actions', { actions: [{ type: 'key', id: 'k', actions: [{ type: 'keyDown', value: k }, { type: 'keyUp', value: k }] }] });
  me.mouse = (x, y, click) => me.call('POST', '/actions', { actions: [{ type: 'pointer', id: 'm', parameters: { pointerType: 'mouse' }, actions: [{ type: 'pointerMove', duration: 0, x: Math.round(x), y: Math.round(y) }, ...(click ? [{ type: 'pointerDown', button: 0 }, { type: 'pointerUp', button: 0 }] : [])] }] });
  await me.call('POST', '/timeouts', { script: 120000, pageLoad: 60000 });
  for (let i = 0, W = w, H = h; i < 3; i++) { await me.call('POST', '/window/rect', { x: 0, y: 0, width: W, height: H }); await sleep(400); const [iw, ih] = await me.ex(() => [innerWidth, innerHeight]); me.size = [iw, ih]; W += w - iw; H += h - ih; if (iw === w && ih === h) break; }
  return me;
}
