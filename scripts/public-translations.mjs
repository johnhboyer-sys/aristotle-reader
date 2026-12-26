// Is each translation served in a held-back work the public one?
//
// Five works have a translation that is kept back (manifests/<Work>-public.yaml).
// The other gates ask which slots a book fills and which translators it names.
// Neither knows whose words stand in a slot: a book left from a private build,
// with Rackham's Politics as its `english`, passes them all. This one reads the
// words, and holds them to the published text in sources/.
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

const RUN = 5;        // words
const LEAST = 0.9;    // of a passage's runs that must be in the source (the least on 26 Dec 2026 was 0.97: our corrections)
const SHORT = 12;     // a passage of fewer words is read with the rest of its file

const ENTITIES = { amp: ' ', lt: ' ', gt: ' ', quot: ' ', nbsp: ' ', mdash: ' ', ndash: ' ', lsquo: "'", rsquo: "'", ldquo: ' ', rdquo: ' ' };
export function plainWords(text) {
  return text.replace(/<(script|style)\b[\s\S]*?<\/\1>|<!--[\s\S]*?-->/gi, ' ').replace(/<[^>]*>/g, ' ')
    .replace(/\[\[[^\]]*\]\]|\[\^[^\]]*\]/g, ' ')
    .replace(/&#(x?)([0-9a-f]+);/gi, (_, x, n) => String.fromCodePoint(parseInt(n, x ? 16 : 10)))
    .replace(/&([a-z]+);/gi, (_, n) => ENTITIES[n.toLowerCase()] ?? ' ')
    .normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().match(/[a-z]+/g) ?? [];
}
const runs = (words) => words.slice(0, Math.max(0, words.length - RUN + 1)).map((_, i) => words.slice(i, i + RUN).join(' '));

export function readPublicSource(dir, root) {
  const folder = path.join(root, 'sources', dir);
  const files = existsSync(folder) ? readdirSync(folder).filter((n) => n.endsWith('.html')) : [];
  const found = new Set(files.flatMap((n) => runs(plainWords(readFileSync(path.join(folder, n), 'utf8')))));
  if (!found.size) throw new Error(`sources/${dir} holds no text: the served translation cannot be checked against it`);
  return found;
}

/** The passages of a file, by slot: a book's texts, or a search index set out again in the order of its positions. */
function passages(kind, doc) {
  const out = [];
  if (kind === 'book') {
    for (const s of doc.segments ?? []) {
      if (s?.english?.text) out.push(['english', s.id, s.english.text]);
      for (const [slot, pieces] of [['secondary', s?.secondary], ['secondary', s?.ross], ['third', s?.third],
        ...Object.entries(s?.overlays ?? {}).map(([id, p]) => [`overlay-${id}`, p])]) {
        for (const p of pieces ?? []) if (p.text) out.push([slot, s.id, p.text]);
      }
    }
    return out;
  }
  const texts = new Map();
  for (const [word, places] of Object.entries(doc)) for (const [seg, at] of places) {
    if (!Number.isInteger(at)) continue;
    (texts.get(seg) ?? texts.set(seg, []).get(seg))[at] = word;
  }
  for (const [seg, words] of texts) out.push([kind, `passage ${seg}`, words.join(' ')]);
  return out;
}

export function scanPublicTranslations(files, { gated, root, sources = PUBLIC_SOURCES, read = readPublicSource }) {
  const problems = [], books = new Map(), cache = new Map();
  let examined = 0, lowest = 1;
  for (const { path: filePath, text } of files) {
    const m = /^data\/([^/]+)\/(?:book-\d+|search\/(english(?:-[^/]+)?))\.json$/.exec(filePath);
    if (!m || !gated.has(m[1])) continue;
    const [, work, index] = m;
    if (!index) books.set(work, (books.get(work) ?? 0) + 1);
    let doc;
    try { doc = JSON.parse(text); } catch { problems.push(`${filePath}: not JSON — cannot check whose translation it holds`); continue; }
    const short = new Map(), bad = new Map(), read_ = new Map();
    const judge = (slot, where, words) => {
      const dir = sources[work]?.[slot];
      if (!dir) { bad.set(slot, `no public text is listed for it in PUBLIC_SOURCES`); return; }
      const all = runs(words);
      if (!all.length) return;
      const known = cache.get(dir) ?? cache.set(dir, read(dir, root)).get(dir);
      const share = all.filter((r) => known.has(r)).length / all.length;
      examined += all.length;
      lowest = Math.min(lowest, share);
      read_.set(slot, true);
      if (share < LEAST && !bad.has(slot)) bad.set(slot, `at ${where}, ${Math.round(share * 100)}% of its words are those of sources/${dir}`);
    };
    for (const [slot, where, passage] of passages(index ? index.replace(/^english-/, '') : 'book', doc)) {
      const words = plainWords(passage);
      if (words.length < SHORT) short.set(slot, [...(short.get(slot) ?? []), ...words]);
      else judge(slot, where, words);
    }
    for (const [slot, words] of short) judge(slot, 'its short passages', words);
    for (const [slot, why] of bad) problems.push(`${filePath}: the "${slot}" translation is not the public one: ${why} — a held-back translation may be in it; build ${work} again from manifests/${work}-public.yaml.`);
    if (!index && !read_.has('english') && !bad.has('english')) problems.push(`${filePath}: no "english" text was read, so whose it is cannot be said.`);
  }
  for (const work of gated) if (!books.has(work)) problems.push(`${work}: none of its books was read — this check is not running for it.`);
  return { ok: problems.length === 0, examined, lowest, problems };
}
