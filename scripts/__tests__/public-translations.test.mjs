import assert from 'node:assert/strict';
import { test } from 'node:test';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PUBLIC_SOURCES, plainWords, readPublicSource, scanDataFiles, scanPublicTranslations, strangeWords } from '../public-translations.mjs';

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
  assert.match(five.problems[0], /Pol\/book-05\.json: the "english" translation is not the public one \(sources\/pol-jowett\): at 1:1a/);
  assert.match(scanPublicTranslations([good, index('Pol', 'english', wrong)], only('Pol')).problems.join(), /search\/english\.json: the "english" translation/);
  // One passage in a book of good ones, and one cut into short pieces.
  const mixed = JSON.stringify({ segments: [{ id: 'a', english: { text: some('pol-jowett') } }, { id: 'b', english: { text: wrong } }] });
  assert.match(scanPublicTranslations([{ path: 'data/Pol/book-01.json', text: mixed }], only('Pol')).problems.join(), /at b/);
  const pieces = wrong.split(' ').reduce((a, w, i) => ((a[Math.floor(i / 9)] ??= []).push(w), a), []).map((w, i) => ({ id: `${i}`, english: { text: w.join(' ') } }));
  assert.match(scanPublicTranslations([{ path: 'data/Pol/book-01.json', text: JSON.stringify({ segments: pieces }) }], only('Pol')).problems.join(), /“.*” is not in it/);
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

// Each of these passed the check as it stood before the second review of the release.
const good = () => book('Pol', { english: { text: some('pol-jowett') } });
const refused = (files, why) => { const r = scanPublicTranslations(files, only('Pol')); assert.equal(r.ok, false, String(why)); assert.match(r.problems.join('\n'), why); };
const foreign = 'some wholly different words that no published version of the work has ever printed anywhere';

test('another hand is found in any file of the work and in any field of a book', () => {
  refused([good(), { ...book('Pol', { english: { text: foreign } }), path: 'data/Pol/book-01-private.json' }], /book-01-private\.json: holds English that is in none/);
  refused([good(), { path: 'data/Pol/chapters.json', text: JSON.stringify({ 1: [{ note: foreign }] }) }], /chapters\.json: holds English/);
  refused([book('Pol', { english: { text: some('pol-jowett') }, privateEnglish: { text: foreign } })], /field segment\.privateEnglish/);
  refused([book('Pol', { english: { text: some('pol-jowett'), draft: foreign } })], /field english\.draft/);
});

test('the third reviewer\'s cases: another folder, places written as text, four words alone', () => {
  const other = some('ee-solomon');
  refused([good(), { ...book('Pol', { english: { text: other } }), path: 'data/Pol/held/book-01.json' }], /held\/book-01\.json: holds English/);
  refused([good(), { path: 'data/Pol/search/english.json', text: JSON.stringify(Object.fromEntries(other.split(' ').map((w, i) => [w, [['0', `${i}`]]]))) }], /search\/english\.json/);
  refused([{ path: 'data/Pol/book-01.json', text: JSON.stringify({ segments: [{ id: 'a', english: { text: some('pol-jowett') } }, { id: 'b', english: { text: 'four wholly different words' } }] }) }], /at b/);
});

test('what stands in brackets is read, but for the marks the reader takes out', () => {
  refused([book('Pol', { english: { text: `${some('pol-jowett')} [[${foreign}]]` } })], /“.*wholly different words/);
  const words = some('pol-jowett').split(' ');
  assert.equal(scanPublicTranslations([book('Pol', { english: { text: `${words.slice(0, 20).join(' ')}[^1.9] [[s3]] ${words.slice(20).join(' ')} [[fig1]]` } })], only('Pol')).ok, true);
});

test('a few strange words are found, alone or among many; a word we corrected is not', () => {
  refused([book('Pol', { english: { text: some('pol-jowett') }, ross: [{ text: 'four wholly different words' }] })], /"secondary" translation is not the public one/);
  refused([good(), index('Pol', 'english-secondary', 'four wholly different words')], /english-secondary\.json: the "secondary"/);
  const words = plainWords(readFileSync(path.join(ROOT, 'sources', 'pol-jowett', 'book-01.html'), 'utf8')).slice(2000, 2100);
  refused([book('Pol', { english: { text: [...words, ...foreign.split(' ').slice(0, 10)].join(' ') } })], /at 1:1a, “.*different/);
  const known = readPublicSource('pol-jowett', ROOT);
  assert.equal(strangeWords(words, known), null);
  assert.equal(strangeWords(words.map((w, i) => (i % 20 === 7 ? 'xyzzy' : w)), known), null);
  assert.equal(strangeWords([...words.slice(0, 50), 'xyzzy', ...words.slice(50)], known), null);
});

test('an empty index, and nothing at all, are not a pass', () => {
  refused([good(), { path: 'data/Pol/search/english.json', text: '{}' }], /search\/english\.json: no "english" text was read/);
  assert.match(scanPublicTranslations([], { gated: new Set(), root: ROOT }).problems.join(), /no translation was read/);
  assert.match(scanDataFiles([], { works: new Set() }).problems.join(), /no data file was read/);
});

test('a shard the listing leaves out may hold a stray word of a held-back work, not a passage', () => {
  const listing = { path: 'data/search-shards/index.json', text: JSON.stringify({ streams: { english: { shards: ['ab'], sources: {} } } }) };
  const shard = (name, n) => ({ path: `data/search-shards/english/${name}.json`, text: JSON.stringify(Object.fromEntries(Array.from({ length: n }, (_, i) => [`w${i}`, { 'Pol/english': [[0, i]] }]))) });
  assert.equal(scanPublicTranslations([good(), listing, shard('ab', 60), shard('cj', 3)], only('Pol')).ok, true);
  refused([good(), listing, shard('ab', 3), shard('zz', 60)], /shards zz are not in/);
  refused([good(), shard('zz', 3)], /index\.json was not read/);
});

test('the phrase index of a held-back work is cut from its public translations', () => {
  const occ = (phrases) => ({ path: 'data/ngrams/english/occ/a-3.json', text: JSON.stringify(Object.fromEntries(phrases.map((p) => [p, { Pol: [1] }]))) });
  const w = some('pol-jowett').split(' ');
  const ours = w.slice(0, 40).map((_, i) => w.slice(i, i + 3).join(' '));
  assert.equal(scanPublicTranslations([good(), occ(ours)], only('Pol')).ok, true);
  refused([good(), occ([...ours, 'quite unheard of', 'purple monkey dishwasher', 'zebra crossing ahead'])], /phrases of Pol/);
});

test('a file under a name nobody knows is refused, whatever it holds', () => {
  const names = (...keys) => scanDataFiles(keys.map((k) => ({ path: `data/${k}`, text: '{}' })), { works: new Set(['EN', 'EE']) });
  assert.deepEqual(names('EN/book-01.json', 'EN/search/english-overlay-peters.json', 'EN/level/book-10.json', 'EN/word-links/ostwald-01.json', 'EN/search/grammar-col.bin',
    'bekker.json', 'lsj/a.json', 'lemmata/_index.json', 'lemmata/abate-2.json', 'reports/quality_EN.md', 'search-shards/english/g_.json', 'ngrams/english/occ/d-3.json').problems, []);
  for (const odd of ['EE/book-01-private.json', 'EE/Rackham.json', 'EE/book-1.json', 'EE-private/book-01.json', 'EN/word_links/ostwald-01.json', 'EN/alignments/ostwald-01.json', 'EN/links/ostwald-01.json', 'EN/word-link/ostwald-01.json', 'EE/held/book-01.json', 'EE/search/secondary.json',
    'EN/word-links/old/ostwald-01.json', 'search-shards/english/old.json', 'old/EN/book-01.json', 'notes.json', 'reports/quality_XX.json', 'EN/search/english.json.bak']) {
    assert.equal(names('EN/book-01.json', odd).problems.length, 1, odd);
  }
});

test('what the build serves now is the public translation throughout', { skip: !existsSync(path.join(ROOT, 'build', 'dist', 'Pol', 'book-01.json')) }, () => {
  const files = gated.flatMap((work) => ['', 'search'].flatMap((d) => readdirSync(path.join(ROOT, 'build', 'dist', work, d))
    .filter((n) => /^(book-\d+|english.*)\.json$/.test(n))
    .map((n) => ({ path: path.posix.join('data', work, d, n), text: readFileSync(path.join(ROOT, 'build', 'dist', work, d, n), 'utf8') }))));
  const r = scanPublicTranslations(files, only(...gated));
  assert.deepEqual(r.problems, []);
  assert.ok(r.examined > 700000);
});
