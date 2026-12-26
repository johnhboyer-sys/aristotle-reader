import assert from 'node:assert/strict';
import { test } from 'node:test';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PUBLIC_SOURCES, plainWords, readPublicSource, scanPublicTranslations } from '../public-translations.mjs';

const ROOT = path.dirname(path.dirname(path.dirname(fileURLToPath(import.meta.url))));
const gated = readdirSync(path.join(ROOT, 'manifests')).filter((n) => n.endsWith('-public.yaml')).map((n) => n.slice(0, -'-public.yaml'.length));
const only = (...works) => ({ gated: new Set(works), root: ROOT });
// Sixty words out of the middle of a source, as the page would print them.
const some = (dir, from = 2000) => plainWords(readFileSync(path.join(ROOT, 'sources', dir, 'book-01.html'), 'utf8')).slice(from, from + 60).join(' ');
const book = (work, segment, n = '01') => ({ path: `data/${work}/book-${n}.json`, text: JSON.stringify({ segments: [{ id: '1:1a', ...segment }] }) });
const index = (work, name, text) => {
  const out = {};
  text.split(' ').forEach((w, i) => (out[w] ??= []).push([0, i]));
  return { path: `data/${work}/search/${name}.json`, text: JSON.stringify(out) };
};

test('every held-back work has its public texts listed, and each is what its public manifest names', () => {
  assert.deepEqual(Object.keys(PUBLIC_SOURCES).sort(), gated.sort());
  for (const [work, slots] of Object.entries(PUBLIC_SOURCES)) {
    const manifest = readFileSync(path.join(ROOT, 'manifests', `${work}-public.yaml`), 'utf8');
    for (const dir of Object.values(slots)) {
      assert.match(manifest, new RegExp(`dir: "?${dir}"?`), `${work}: ${dir}`);
      assert.ok(readPublicSource(dir, ROOT).size > 1000, dir);
    }
    assert.equal(new Set(manifest.match(/^\s+dir: \S+/gm)).size, Object.keys(slots).length, `${work}: a slot is not listed`);
  }
});

test('the public translation passes, in a book and in its search index', () => {
  const text = some('pol-jowett');
  const r = scanPublicTranslations([book('Pol', { english: { text }, ross: [{ text: some('pol-ellis') }] }), index('Pol', 'english', text)], only('Pol'));
  assert.deepEqual(r.problems, []);
  assert.ok(r.examined > 100);
});

test('another translation in a public slot is refused, though nothing names it', () => {
  const good = book('Pol', { english: { text: some('pol-jowett') } });
  const wrong = some('pol-ellis');      // stands for the held-back one, which is not in the repository
  const five = scanPublicTranslations([good, book('Pol', { english: { text: wrong } }, '05')], only('Pol'));
  assert.equal(five.problems.length, 1);
  assert.match(five.problems[0], /Pol\/book-05\.json: the "english" translation is not the public one: at 1:1a/);
  assert.match(scanPublicTranslations([good, index('Pol', 'english', wrong)], only('Pol')).problems.join(), /search\/english\.json: the "english" translation/);
  // One passage in a book of good ones, and one cut into short pieces.
  const mixed = JSON.stringify({ segments: [{ id: 'a', english: { text: some('pol-jowett') } }, { id: 'b', english: { text: wrong } }] });
  assert.match(scanPublicTranslations([{ path: 'data/Pol/book-01.json', text: mixed }], only('Pol')).problems.join(), /at b/);
  const pieces = wrong.split(' ').reduce((a, w, i) => ((a[Math.floor(i / 9)] ??= []).push(w), a), []).map((w, i) => ({ id: `${i}`, english: { text: w.join(' ') } }));
  assert.match(scanPublicTranslations([{ path: 'data/Pol/book-01.json', text: JSON.stringify({ segments: pieces }) }], only('Pol')).problems.join(), /short passages/);
});

test('a slot nobody listed, an unread book and a missing work are refused', () => {
  const english = { text: some('ee-solomon') };
  assert.match(scanPublicTranslations([book('EE', { english, third: [{ text: english.text }] })], only('EE')).problems.join(), /"third".*PUBLIC_SOURCES/);
  assert.match(scanPublicTranslations([book('EE', {})], only('EE')).problems.join(), /no "english" text was read/);
  assert.match(scanPublicTranslations([{ path: 'data/EE/book-01.json', text: '{' }], only('EE')).problems.join(), /not JSON/);
  assert.match(scanPublicTranslations([book('EE', { english })], only('EE', 'Pol')).problems.join(), /Pol: none of its books was read/);
  assert.equal(scanPublicTranslations([book('EN', { english: { text: 'anything at all' } }), book('EE', { english })], only('EE')).ok, true);
  assert.throws(() => readPublicSource('no-such-folder', ROOT), /holds no text/);
});

test('what the build serves now is the public translation throughout', { skip: !existsSync(path.join(ROOT, 'build', 'dist', 'Pol', 'book-01.json')) }, () => {
  const files = gated.flatMap((work) => ['', 'search'].flatMap((d) => readdirSync(path.join(ROOT, 'build', 'dist', work, d))
    .filter((n) => /^(book-\d+|english.*)\.json$/.test(n))
    .map((n) => ({ path: path.posix.join('data', work, d, n), text: readFileSync(path.join(ROOT, 'build', 'dist', work, d, n), 'utf8') }))));
  const r = scanPublicTranslations(files, only(...gated));
  assert.deepEqual(r.problems, []);
  assert.ok(r.examined > 500000);
});
