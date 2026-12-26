// Is what the site serves only what it means to serve?
//
// Five works have a translation that is kept back (manifests/<Work>-public.yaml).
// The other gates ask which slots a book fills and which translators it names.
// Neither knows whose words stand in a slot: a book left from a private build,
// with Rackham's Politics as its `english`, passes them all. Two gates here:
//
// scanDataFiles          every file in the data has a name this list knows
// scanPublicTranslations every English passage in those five works, in whatever
//                        file or field, is word for word the published text in
//                        sources/, but for single words we have corrected
//
// They say what may be there and refuse the rest, so a new kind of file or
// field must be added here before it can be deployed.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';

/** The public text of every slot a held-back work serves, as a folder of sources/. Written out by hand, like
 * GATED_SLOT_BASELINE: a slot or a work that is not here is refused. */
export const PUBLIC_SOURCES = {
  Cat: { english: 'cat-edghill', secondary: 'cat-taylor', 'overlay-owen': 'cat-owen' },
  EE: { english: 'ee-solomon' },
  Int: { english: 'int-edghill', secondary: 'int-taylor', 'overlay-owen': 'int-owen' },
  Meta: { english: 'meta-ross' },
  Pol: { english: 'pol-jowett', secondary: 'pol-ellis' },
};

// ── File names ──────────────────────────────────────────────────────────────

const OF_A_WORK = new RegExp('^(?:(?:analyses|chapters|chapter-titles|columns|figures|footnotes|manifest|quotations|rows|sidenotes|third-titles)\\.json'
  + '|(?:level/)?book-\\d\\d\\.json|word-links/[a-z]+-\\d\\d\\.json|search/grammar-col\\.bin'
  + '|search/(?:eng-chapters|english|english-secondary|english-third|english-overlay-[a-z0-9_]+|grammar-dict|greek_form|greek_lemma|meta|offsets|running)\\.json)$');
const OF_ALL = new RegExp('^(?:(?:bekker|lemma-accents|lemmata|lsj-heads)\\.json|(?:lemma-map|lemma-picker|lsj)/[a-z_-]+\\.json|lemmata/(?:_index|[a-z0-9-]+)\\.json'
  + '|ngrams/(?:summary|english-segments)\\.json|ngrams/(?:english|form|lemma)/(?:occ/)?[a-z0-9_-]+\\.json'
  + '|reports/(?:quality_([A-Za-z]+)\\.(?:json|md)|(?:missing_lemmata|sigla_log|summary|unmatched)\\.json|validation_report\\.(?:json|md))'
  + '|search-shards/(?:index|summary)\\.json|search-shards/(?:english|form|lemma)/[a-z_]{2}\\.json)$');

/** `works`: the ids a folder of the data may have. */
export function scanDataFiles(files, { works }) {
  const problems = [];
  let examined = 0;
  for (const { path: filePath } of files) {
    examined++;
    const key = filePath.replace(/^data\//, '');
    const [, work, rest] = /^([^/]+)\/(.+)$/.exec(key) ?? [];
    const all = OF_ALL.exec(key);
    if (all ? !all[1] || works.has(all[1]) : works.has(work) && OF_A_WORK.test(rest)) continue;
    problems.push(`${filePath} is not a file the site's data is known to hold — take it out, or, if a build now writes it, add it to scripts/public-translations.mjs and say what checks its text.`);
  }
  if (!examined) problems.push('no data file was read — this check is not running.');
  return { ok: problems.length === 0, examined, problems };
}

// ── Whose words ─────────────────────────────────────────────────────────────

const RUN = 5;       // words
const STRETCH = 6;   // more runs on end than this, none of them in the source, are someone else's words. One word of
                     // ours, corrected or put in, breaks five; the most in the data of 26 Dec 2026 was five.
const LOOSE = 25;    // postings of a held-back work in shards the listing leaves out (a deploy keeps old ones; there were 3)

const ENTITIES = { amp: ' ', lt: ' ', gt: ' ', quot: ' ', nbsp: ' ', mdash: ' ', ndash: ' ', lsquo: "'", rsquo: "'", ldquo: ' ', rdquo: ' ' };
// The marks the reader itself takes out (EN_FOOTNOTE and EN_SIDENOTE, shared/lib/search.ts), and no others.
const MARKS = /\[\[(?:s|fig)\d+\]\]|\[\^[0-9A-Za-z_.*\u2020]+\]/g;
export function plainWords(text) {
  return text.replace(/<(script|style)\b[\s\S]*?<\/\1>|<!--[\s\S]*?-->/gi, ' ').replace(/<[^>]*>/g, ' ').replace(MARKS, ' ')
    .replace(/&#(x?)([0-9a-f]+);/gi, (_, x, n) => String.fromCodePoint(parseInt(n, x ? 16 : 10)))
    .replace(/&([a-z]+);/gi, (_, n) => ENTITIES[n.toLowerCase()] ?? ' ')
    .normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().match(/[a-z]+/g) ?? [];
}
const grams = (words, n) => words.slice(0, Math.max(0, words.length - n + 1)).map((_, i) => words.slice(i, i + n).join(' '));

/** A published text as its runs of one to RUN words. */
export function readPublicSource(dir, root) {
  const folder = path.join(root, 'sources', dir);
  const files = existsSync(folder) ? readdirSync(folder).filter((n) => n.endsWith('.html') || n === 'footnotes.json') : [];
  const found = new Set();
  for (const n of files) {
    const text = readFileSync(path.join(folder, n), 'utf8');
    for (const part of n.endsWith('.json') ? Object.values(JSON.parse(text)) : [text]) {
      const words = plainWords(part);
      for (let k = 1; k <= RUN; k++) for (const g of grams(words, k)) found.add(g);
    }
  }
  if (!found.size) throw new Error(`sources/${dir} holds no text: the served translation cannot be checked against it`);
  return found;
}

/** The longest stretch of `words` that `known` does not have, or null when it has them all but for single words. */
export function strangeWords(words, known) {
  if (words.length < RUN) return words.length && !known.has(words.join(' ')) ? words.join(' ') : null;
  let on = 0, worst = 0, end = 0;
  grams(words, RUN).forEach((g, i) => {
    on = known.has(g) ? 0 : on + 1;
    if (on > worst) { worst = on; end = i; }
  });
  const all = words.length - RUN + 1;
  // A short passage need not hold a whole stretch: most of it must be known.
  return worst > STRETCH || (worst && worst * 2 > all) ? words.slice(end - worst + 1, end + RUN).slice(0, 12).join(' ') : null;
}

const SEGMENT = new Set(['id', 'column', 'greek', 'english', 'ross', 'secondary', 'third', 'overlays', 'chapterStarts']);
const ENGLISH = new Set(['text', 'bekker', 'markers', 'notes', 'moved', 'away', 'paraStart', 'italics']);
const PIECE = new Set(['text', 'bekker', 'chapter', 'cont', 'para', 'tables', 'italics']);
// Files of a held-back work whose English is not a translation's: the dictionary's glosses and parsings, the names of
// the editions, the Greek without its spaces, and the places where others quote the work.
const NOT_TRANSLATION = new Set(['analyses.json', 'manifest.json', 'search/running.json', 'quotations.json']);

/** A book's texts as [slot, where, text], and the fields nobody has said are safe. */
function bookTexts(doc) {
  const out = [], odd = new Set();
  const look = (o, known, at) => { for (const k of Object.keys(o ?? {})) if (!known.has(k)) odd.add(`${at}.${k}`); };
  look(doc, new Set(['book', 'segments']), 'book');
  for (const s of doc.segments ?? []) {
    look(s, SEGMENT, 'segment');
    look(s?.english, ENGLISH, 'english');
    if (typeof s?.english?.text === 'string') out.push(['english', s.id, s.english.text]);
    for (const [slot, pieces] of [['secondary', s?.secondary], ['secondary', s?.ross], ['third', s?.third],
      ...Object.entries(s?.overlays ?? {}).map(([id, p]) => [`overlay-${id}`, p])]) {
      for (const p of pieces ?? []) { look(p, PIECE, slot); if (typeof p?.text === 'string') out.push([slot, s.id, p.text]); }
    }
  }
  return { out, odd };
}
/** A search index set out again in the order of its positions. */
function indexTexts(slot, doc) {
  const texts = new Map();
  for (const [word, places] of Object.entries(doc)) for (const [seg, at] of places) {
    (texts.get(seg) ?? texts.set(seg, []).get(seg)).push([Number.isInteger(at) ? at : -1, word]);
  }
  return [...texts].map(([seg, words]) => [slot, `passage ${seg}`, words.sort((a, b) => a[0] - b[0]).map((w) => w[1]).join(' ')]);
}
/** Every string of any other file, keys too. */
function* strings(o) {
  if (typeof o === 'string') yield o;
  else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (!Array.isArray(o)) yield k; yield* strings(v); }
}

export function scanPublicTranslations(files, { gated, root, sources = PUBLIC_SOURCES, read = readPublicSource }) {
  const problems = [], books = new Map(), cache = new Map(), loose = new Map();
  const phrases = new Map();
  let listed = null, examined = 0;
  const source = (dir) => cache.get(dir) ?? cache.set(dir, read(dir, root)).get(dir);
  const ofWork = (work) => ({ has: (g) => Object.values(sources[work] ?? {}).some((dir) => source(dir).has(g)) });
  const advice = (work) => `a held-back translation may be in it; build ${work} again from manifests/${work}-public.yaml.`;
  for (const { path: filePath, text } of files) {
    const shard = /^data\/search-shards\/(?:index|english\/([^/]+))\.json$/.exec(filePath);
    const phrase = /^data\/ngrams\/english\/occ\//.test(filePath);
    const [, work, name] = /^data\/([^/]+)\/(.+)\.json$/.exec(filePath) ?? [];
    if (!shard && !phrase && !gated.has(work)) continue;
    let doc;
    try { doc = JSON.parse(text); } catch { problems.push(`${filePath}: not JSON — cannot check whose translation it holds`); continue; }

    if (shard) {
      if (!shard[1]) { listed = new Set(doc?.streams?.english?.shards ?? []); continue; }
      const own = Object.entries(doc).flatMap(([word, by]) => Object.entries(by ?? {}).filter(([src]) => gated.has(src.split('/')[0])).map(([src, places]) => [word, src, places.length]));
      if (own.length) loose.set(shard[1], own);
      continue;
    }
    if (phrase) {
      for (const [words, by] of Object.entries(doc)) for (const w of Object.keys(by ?? {})) {
        if (!gated.has(w)) continue;
        const count = phrases.get(w) ?? phrases.set(w, { all: 0, odd: [] }).get(w);
        count.all++;
        if (strangeWords(plainWords(words), ofWork(w))) count.odd.push(words);
      }
      continue;
    }

    const bad = new Map(), seen = new Set(), short = new Map();
    const judge = (slot, where, words, known) => {
      const strange = strangeWords(words, known);
      examined += words.length;
      if (words.length) seen.add(slot);
      if (strange && !bad.has(slot)) bad.set(slot, `at ${where}, “${strange}” is not in it`);
    };
    const index = /^search\/english(?:-(.+))?$/.exec(name);
    if (/^book-\d+$/.test(name) || index) {
      const { out, odd } = index ? { out: indexTexts(index[1] ?? 'english', doc), odd: [] } : bookTexts(doc);
      if (!index) books.set(work, (books.get(work) ?? 0) + 1);
      for (const field of odd) problems.push(`${filePath}: the field ${field} is not one a book is known to have, so whose words it holds cannot be said; ${advice(work)}`);
      for (const [slot, where, passage] of out) {
        const dir = sources[work]?.[slot];
        const words = plainWords(passage);
        if (!dir) bad.set(slot, 'no public text is listed for it in PUBLIC_SOURCES');
        else judge(slot, where, words, source(dir));
        if (passage.trim() && !words.length) short.set(slot, where);
      }
      for (const slot of index ? [index[1] ?? 'english'] : ['english']) {
        if (!seen.has(slot) && !bad.has(slot)) problems.push(`${filePath}: no "${slot}" text was read, so whose it is cannot be said.`);
      }
      for (const [slot, why] of bad) problems.push(`${filePath}: the "${slot}" translation is not the public one (sources/${sources[work]?.[slot]}): ${why} — ${advice(work)}`);
    } else if (!NOT_TRANSLATION.has(`${name}.json`)) {
      for (const s of strings(doc)) {
        const words = plainWords(s);
        if (words.length < RUN) continue;
        judge('text', 'one of its strings', words, ofWork(work));
      }
      if (bad.has('text')) problems.push(`${filePath}: holds English that is in none of ${work}'s public translations: ${bad.get('text')} — ${advice(work)}`);
    }
  }

  // A shard the listing leaves out is served all the same. Old ones hold a stray word or two.
  const strays = [...loose].filter(([name]) => !listed?.has(name)).flatMap(([name, own]) => own.map((o) => [name, ...o]));
  const many = strays.reduce((n, s) => n + s[3], 0);
  if (loose.size && !listed) problems.push('data/search-shards/index.json was not read, so which shards the search uses cannot be said.');
  else if (many > LOOSE) problems.push(`the search shards ${[...new Set(strays.map((s) => s[0]))].slice(0, 5).join(', ')} are not in data/search-shards/index.json and hold ${many} words of ${[...new Set(strays.map((s) => s[2]))].join(', ')} — whose they are cannot be said; take those files out.`);
  // The phrases are cut from the same texts, corrected words and all; a translation of another hand shares few of them.
  for (const [w, { all, odd }] of phrases) {
    if (odd.length * 20 > all) problems.push(`data/ngrams/english holds ${odd.length} phrases of ${w} (of ${all}) that are in none of its public translations, such as “${odd[0]}” — build the phrase index again.`);
  }
  for (const work of gated) if (!books.has(work)) problems.push(`${work}: none of its books was read — this check is not running for it.`);
  if (!examined) problems.push('no translation was read — this check is not running.');
  return { ok: problems.length === 0, examined, strays: many, phrases: Object.fromEntries([...phrases].map(([w, p]) => [w, [p.all, p.odd.length]])), problems };
}
