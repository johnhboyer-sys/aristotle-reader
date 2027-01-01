<script lang="ts">
  import { onMount, onDestroy, tick } from 'svelte';
  import { fade } from 'svelte/transition';
  import { rowGroups } from '../lib/row-groups';
  import { lineIndex, runTick } from '../lib/moved-lines';
  import { hitTokens, fetchBook, parseBekker, lineAnchor, lineRef, nearestLineAnchor, fetchSidenotes, fetchFigures, fetchQuotations, fetchLevel, fetchWordLinks, type LevelData, type Segment, type GreekLine, type Token, type BookData, type OverlayPiece, type Quotation, anchorCite, citeOfId, citeLabelOf, isChapterSection, isNonBekker, tickCite } from '../lib/data';
  import { curveAt, levelBoxHeight, READ } from '../lib/level-columns';
  import { planSlide, slidingBox, slidingBoxes, WordSlide } from '../lib/word-slide';
  import { scrollPlacing, tapScroll, type Placed } from '../lib/tap-scroll';
  import { animateLevel, centreTarget, clearLevel, focusIsVisible, levelViewportHeight, scrollToPlace, setupLevel, stopLevelAnimation, updateLevel, watchBekkerTick, type LeveledRow } from '../lib/level-layout';
  import { englishQueryUnits, greekFold } from '../lib/search';
  import { markEnglishHtml, overlayPieces } from '../lib/english-hit';
  import { measureGreekTrack as measureTrack, measuresGreekTrack } from '../lib/greek-track';
  import { curlyEnglish, curlyEnglishHtml, greekElision } from '../lib/typography';
  import { italicTags, markItalics } from '../lib/italics';
  import { sanitizeHtml } from '../lib/html';
  import { firstLine, WordLinks, wrapWords, type WordLinkData } from '../lib/word-links';
  import { lineParts, cellParts, locateToken, type LinePart } from '../lib/line-parts';
  import { getWork, visibleTranslations, plainFull, bookLabel as workBookLabel, type TranslationRef } from '../lib/works';
  import { touchRecent } from '../lib/resume';
  import { restoreReaderFonts, type GFont, type EFont } from '../lib/reader-fonts';
  import WordPopup from './WordPopup.svelte';
  import FootnotePopup from './FootnotePopup.svelte';
  import EndnoteSidebar from './EndnoteSidebar.svelte';
  import QuotationMarker from './QuotationMarker.svelte';

  export let work: string = 'EN';
  export let bookNum: number = 1;
  // The book's segments, read at build time and passed by ReaderShell.astro so
  // the reading text is server-rendered into the static HTML (crawlable, instant
  // paint) and the island hydrates over it. When absent (e.g. a future dynamic
  // mount), the reader falls back to fetching the JSON in onMount as before.
  export let bookData: BookData | null = null;
  // Optional per-chapter section titles {chapter: title} for this book, passed
  // by ReaderShell from chapter-titles.json. Shown in the chapter heading in
  // place of "Chapter N" (used by non-Bekker works like the Isagoge).
  export let chapterTitles: Record<string, string> = {};
  // A translation's OWN chapter titles for this book, {transId: {chapter: title}}
  // — passed by ReaderShell from third-titles.json. Ostwald heads every chapter
  // with a title of his own ("(e) Theoretical wisdom"), which belongs over his
  // column rather than in the shared chapter heading. A title may carry the
  // footnote reference its heading bore.
  export let transTitles: Record<string, Record<string, string>> = {};
  // The site's B design (ReaderShell.astro passes it). B draws its own chrome:
  // the head lives in the shell, and the reader fills the book head, the Aa
  // and translation menus and the word panel in B's markup. The desktop app
  // leaves it off and keeps the settings sidebar and controls strip.
  export let b = false;

  const workMeta = getWork(work);
  // Non-Bekker works (e.g. Porphyry's Isagoge) are cited by Busse page, not a
  // Bekker column:line. For them the reader relabels the column reference (p. N),
  // hides the per-line Greek numbers and the interpolated English gutter, and
  // titles each section from chapterTitles instead of "Chapter N".
  const busse = workMeta?.citation?.scheme === 'busse';
  const hideLineNums = busse && workMeta?.citation?.hideLineNumbers === true;
  // A work cited by chapter.section (the Athenian Constitution) rides synthetic
  // columns too ("49a" is chapter 49), so it shares the Isagoge's hidden column
  // label, chapter span and Bekker jump (`nonBekker`) — but not its sidenotes,
  // figures or layout, which stay on `busse`. Each Greek line is a section.
  const chapterSection = isChapterSection(workMeta);
  const nonBekker = isNonBekker(workMeta);
  // Analytical sidenotes ({N: text}) for a busse work, floated into a right rail.
  let sidenotesData: Record<string, string> = {};
  if (busse) fetchSidenotes(work).then(d => { sidenotesData = d; }).catch(() => {});
  // Diagrams ({N: html}) rendered inline at [[figN]] markers (Tree of Porphyry).
  let figuresData: Record<string, string> = {};
  if (busse) fetchFigures(work).then(d => { figuresData = d; }).catch(() => {});
  // Curated quotation citations, asked for only by a work flagged as having
  // them. Missing file → empty map, no markers, no DOM.
  let quoteStarts: Map<string, Quotation[]> = new Map();
  if (workMeta?.quotations) fetchQuotations(work).then((rows) => {
    if (!Array.isArray(rows) || rows.length === 0) return;
    const m = new Map<string, Quotation[]>();
    for (const q of rows) {
      const k = `${q.column}:${q.lo}`;
      const list = m.get(k);
      if (list) list.push(q);
      else m.set(k, [q]);
    }
    quoteStarts = m;
  }).catch(() => {});
  const translations = workMeta ? visibleTranslations(workMeta) : [];
  // The reader can render any number of translations. The primary parallel
  // chunk is the 'english' slot; every other translation is a chapter-anchored
  // overlay read from its segment field (secondary / third / overlays[id]).
  // `secondaries` is the ordered list of non-primary translations.
  const engSlot = translations.find(t => t.slot === 'english');
  const thirdSlot = translations.find(t => t.slot === 'third');  // bears footnotes/tables
  // The translation(s) whose prose carries [^label] footnote markers
  // (Ostwald's third slot, a primary like the Isagoge's Owen, or — Phase 4B —
  // any imported overlay whose file carried a footnotes block, flagged via
  // the same TranslationRef.footnotes bit by desktop/src/lib/imports.ts's
  // installHooks). Every such id's column renders the markers and opens the
  // footnote popup. thirdSlot is ALWAYS included (not just as a fallback when
  // nothing is explicitly flagged) so an import gaining footnotes:true never
  // silently un-flags Ostwald — this generalizes the old single-id
  // `fnTransId` without changing behavior for any existing work (today,
  // across the whole corpus, this set never has more than one member: either
  // the one explicitly-flagged translation, or thirdSlot — never both, since
  // no work currently combines them).
  const fnTransIds = new Set([
    ...translations.filter(t => t.footnotes).map(t => t.id),
    ...(thirdSlot ? [thirdSlot.id] : []),
  ]);
  const secondaries = translations.filter(t => t.slot !== 'english');
  const canCompare = translations.length >= 2;
  // Overlay pieces for a translation in a segment, selected by its slot (shared
  // with search, which places a hit in the same slices).
  const piecesFor = overlayPieces;
  const transById = (id: string | null | undefined): TranslationRef | null =>
    id ? (translations.find(t => t.id === id) ?? null) : null;

  // §Phase-4B-revised (John's call 2026-07-06): an imported translation's own
  // converter-derived chapter title is this edition's editorial paratext, not
  // work-level chrome — it renders as a small unaligned heading INSIDE that
  // import's own overlay column (see transFlow below), never merged into the
  // shared chapterTitles heading map above. Resolved through a window-level
  // hook installed by desktop/src/lib/imports.ts's installHooks(), the same
  // site-shared pattern __ARISTOTLE_IMPORT_FOOTNOTE_HOOK__ uses (see
  // FootnotePopup.svelte) — this component is SHARED with the static site
  // build, which never installs the hook, so the lazy read below is always
  // undefined there: inert, byte-identical rendering. Render-only: sourced
  // from ImportRecord.titles, never written into any offset-bearing text
  // stream, so no anchor ever shifts.
  function importChapterTitle(transId: string, chapter: string | null): string {
    if (!chapter) return '';
    const hook = (globalThis as {
      __ARISTOTLE_IMPORT_TITLE_HOOK__?: (work: string, id: string, book: number, chapter: string) => string | null;
    }).__ARISTOTLE_IMPORT_TITLE_HOOK__;
    // The desktop app answers for an imported work; on the site the titles are
    // built data (transTitles), keyed by the translation that wrote them —
    // Ostwald's chapter headings are his, so they belong over his column only.
    return (hook ? hook(work, transId, bookNum, chapter) : null)
      ?? transTitles[transId]?.[chapter] ?? '';
  }
  // A title may carry the footnote its heading bore: strip the marker for the
  // Greek column's invisible spacer, which only needs the same one-line height.
  const titleText = (s: string) => s.replace(/\[\^[\w.*†]+\]/g, '').trim();

  // Compare mode shows two translations side by side; which two is chosen in the
  // settings sidebar. Defaults: primary + first secondary. Persisted per work.
  let compareLeft: string = engSlot?.id ?? translations[0]?.id ?? 'english';
  let compareRight: string = secondaries[0]?.id ?? translations[1]?.id ?? compareLeft;
  const CMPL_KEY = `reader-cmpl-${work}`;
  const CMPR_KEY = `reader-cmpr-${work}`;
  function saveCompare() {
    try { localStorage.setItem(CMPL_KEY, compareLeft); localStorage.setItem(CMPR_KEY, compareRight); } catch {}
  }

  // Seeded from the build-time prop so SSR renders the text; stays empty (and
  // `loading` true) only in the fetch-fallback path.
  let segments: Segment[] = bookData?.segments ?? [];
  let loading = !bookData;
  let error = '';

  // Search jump-in: highlight query terms + scroll to a line (?hlg=&hle=&loc=).
  let hlGrkFolds: string[] = [];
  let hlEngUnits: string[][] = [];
  let hlEngPhrase = false;
  let hlEngForms = false;   // ?hlf=any: the search matched any form of each word
  // A search hit's exact Greek tokens (?hlt=<column>:<pos>,…), whatever kind
  // of search found them — a lemma, a grammatical form, words near each other.
  // Without it (an older link) the typed words are matched as before.
  let hitCol = '';
  let hitPos: number[] = [];
  $: hitSet = hitCol ? hitTokens(segments, hitCol, hitPos) : null;
  // The English query to mark. Passed into every template call that marks
  // words, not read from scope inside them: the page is rendered on the
  // server before onMount reads the query, and a legacy-mode template re-runs
  // a call only when something named in it changes. Read from scope, the
  // marks appeared only when some other change (a new translation) happened
  // to re-render the column — never for a hit in the default translation.
  type EngMarks = { units: string[][]; phrase: boolean; forms: boolean };
  $: engMarks = { units: hlEngUnits, phrase: hlEngPhrase, forms: hlEngForms } as EngMarks;
  let targetId: string | null = null;

  // Which translation fills the English column: a translation id from the
  // registry (its slot decides what renders) or 'compare' = both slots side by
  // side. Persisted per work (works carry different translations).
  // First-load translation: the work's preferred default if it names one (and
  // it's actually visible in this build), else the primary 'english' slot. A
  // saved choice or ?trans= query param overrides this in onMount.
  const defaultTrans = translations.find(t => t.id === workMeta?.defaultTranslation)?.id;
  let trans: string = defaultTrans ?? engSlot?.id ?? translations[0]?.id ?? 'english';
  // The translation ids currently on screen: the single selection, or the two
  // compare columns. Drives the gutter disclaimer and the citation strip.
  $: shownTransIds = trans === 'compare' ? [compareLeft, compareRight] : [trans];
  // Whether a translation carries any approximate (interpolated) Bekker ticks in
  // a segment — overlays whose gutter is fully anchored show none, so the note
  // is suppressed for them.
  const transApprox = (seg: Segment, id: string): boolean => {
    const t = transById(id);
    if (!t) return false;
    if (t.slot === 'english') return !!seg.english?.bekker?.some((x) => !x.real);
    return piecesFor(seg, t).some((p) => p.bekker?.some((x) => !x.real));
  };
  $: hasApproxTicks = view !== 'greek'
    && segments.some((seg) => shownTransIds.some((id) => transApprox(seg, id)));
  const TRANS_KEY = `reader-trans-${work}`;
  const CITE_KEY  = 'reader-cite-copy';
  const LEVEL_KEY = 'reader-level';
  // The "ℹ︎ Bekker numbers" popover (upright = placed, italic = estimate).
  let bekkerInfoOpen = false;
  let citeCopy = true;
  function saveCiteCopy() { try { localStorage.setItem(CITE_KEY, String(citeCopy)); } catch {} }
  let levelEnabled = true;
  // On unless the reader has asked the system to reduce motion; either way the Aa menu (or the desktop sidebar) turns it
  // on or off, and only a choice that differs from that default is stored.
  function levelDefault(): boolean {
    try { return !matchMedia('(prefers-reduced-motion: reduce)').matches; } catch { return true; }
  }
  // The system setting changing while a book is open moves the default, unless the reader has chosen.
  let motionQuery: MediaQueryList | null = null;
  function onMotionChange() {
    let saved: string | null = null;
    try { saved = localStorage.getItem(LEVEL_KEY); } catch {}
    if (saved === null) levelEnabled = levelDefault();
  }
  function saveLevel() {
    try {
      if (levelEnabled === levelDefault()) localStorage.removeItem(LEVEL_KEY);
      else localStorage.setItem(LEVEL_KEY, levelEnabled ? '1' : '0');
    } catch {}
  }
  // The last single-translation choice, remembered so leaving compare mode
  // returns to it (and so the picker has something to display in compare).
  let lastSingle: string = trans;
  function setTrans(t: string) {
    trans = t;
    if (t !== 'compare') lastSingle = t;
    try { localStorage.setItem(TRANS_KEY, t); } catch {}
  }
  // The dropdowns select WHICH translation; mode (single vs compare) is chosen
  // in the settings sidebar. Picking a translation always means "show me this
  // one" — including from compare mode, which it exits.
  $: pickValue = trans === 'compare' ? lastSingle : trans;
  function onPick(e: Event) {
    setTrans((e.currentTarget as HTMLSelectElement).value);
  }

  // ── Settings sidebar ──────────────────────────────────────────────────────
  let settingsOpen = false;
  const FS_KEY = `reader-fs-${work}`;
  const LH_KEY = `reader-lh-${work}`;
  const COLW_KEY = `reader-colw-${work}`;
  // Base CSS values from global.css; scale as multipliers (1.0 = default).
  const FS_GREEK_BASE = 1.05;
  const FS_ENG_BASE   = 1.08;
  const LH_GREEK_BASE = 1.7;
  const LH_ENG_BASE   = 1.72;
  let fsScale = 1.0;
  let lhScale = 1.0;
  // Column-width scale: multiplies the layout's width caps (reader measure,
  // mono-view column measure) via --colw-scale; 1.0 = the stock layout.

  // ── The shared Greek track ──────────────────────────────────────────────
  // Every .seg-row is its own grid, so `grid-template-columns: max-content …`
  // sizes the Greek column to THAT block's longest line. Blocks differ, so the
  // English column — and the marginal Bekker numbers with it — starts at a
  // different x on every block: 73px of drift across the first ten blocks of
  // NE I alone, which reads as the numbers wandering down the page.
  //
  // One width for the whole work fixes it, and it is the same number the
  // greek-only view wants: the widest Greek line there is, shared by every
  // section, centred, so nothing wraps that needn't.
  //
  // Measured, not computed: the width depends on the face, its size, and which
  // glyphs the work actually uses. Measure by letting the column take its
  // natural width for one synchronous pass, then read the widest line back.
  let greekTrack = 0;
  // Re-measure whenever the number changes: a new book brings different lines,
  // and the type scale changes their width. NOT on window resize — the natural
  // width of a line does not depend on the viewport, only on the type.
  // document.fonts.ready matters more than it looks: Cardo arrives after first
  // paint, and a track measured in the fallback face is measurably narrow.
  // The key carries the SEGMENT COUNT, which is what makes a cold load work.
  // The desktop app mounts with bookData=null, so the first pass renders a
  // loading placeholder with no .reader-body at all and measures nothing;
  // without the count the key was already spent and the real segments were
  // never measured. Whether the fetch beat document.fonts.ready then decided
  // whether the track was ever taken — it read as "fixed" on a warm cache and
  // "still broken" on a cold one.
  //
  // A count rather than retry-until-success: retrying re-enters this reactive
  // block on every failure, and anywhere a rect is always 0 (any non-layout
  // test environment) that is an unbounded microtask loop — it killed a vitest
  // worker. Asking again only when the data actually changed cannot spin.
  //
  // colScale is deliberately absent: the column-width slider scales the caps
  // around the Greek, never the natural width of a line, so including it
  // forced a full-book relayout for a number that cannot have changed.
  let trackKey = '';
  $: if (typeof document !== 'undefined' && enrichedSegments) {
    // `view` belongs in the key too: in view-english the Greek column is
    // display:none and every line measures 0, so the track has to be taken
    // again when Greek comes back, or the per-block fallback returns.
    const key = `${work}/${bookNum}/${view}/${fsGreek}/${fsScale}/${enrichedSegments.length}`;
    if (key !== trackKey) {
      trackKey = key;
      tick()
        .then(() => document.fonts?.ready ?? Promise.resolve())
        .then(() => measureGreekTrack());
    }
  }

  // A face that registers after fonts.ready — Google Fonts can deliver the
  // Greek unicode-range subset late — never fires ready again, so a track
  // measured in the fallback face would stay narrow until the reader happened
  // to change view or type size.
  onMount(() => {
    const fonts = document.fonts;
    if (!fonts?.addEventListener) return;
    // Just re-measure. The key is not touched: it already reflects the data
    // and the type scale, and neither changed — only the face did.
    const again = () => { measureGreekTrack(); };
    fonts.addEventListener('loadingdone', again);
    return () => fonts.removeEventListener('loadingdone', again);
  });

  // Thin wrapper: the measurement itself lives in lib/greek-track so the
  // sequencing defect it exists to prevent — measuring before the lines are
  // rendered — can be tested without mounting a reader.
  function measureGreekTrack(): boolean {
    scheduleEven();
    if (b) return true;
    // A chapter-section work takes no measured track: its sections wrap in the
    // bounded column global.css / desktop.css give it.
    if (!measuresGreekTrack(workMeta)) return false;
    const measured = measureTrack(document.querySelector<HTMLElement>('.reader-body'));
    // 0 means nothing was measurable, not a width. Publish it anyway so the
    // var is dropped rather than pinning the column to a stale number, and
    // report false so the caller knows the key was not earned.
    greekTrack = measured;
    return measured > 0;
  }
  let colScale = 1.0;

  // Full Greek lines are opt-in; the default grid keeps equal columns.
  let fullGreek = false;
  let fullGreekFits = false;
  // Continuous prose ("Greek lines" in the Aa menu) is opt-in: the default keeps one Bekker line to a line,
  // which wraps line by line once the column is narrower than a line. With it
  // on, the lines run together as one paragraph and each number stays in the
  // margin where its line starts.
  let runningGreek = false;
  function saveRunningGreek() {
    try { if (runningGreek) localStorage.setItem('reader-running-greek', '1'); else localStorage.removeItem('reader-running-greek'); } catch {}
  }
  function saveFullGreek() {
    try { if (fullGreek) localStorage.setItem('reader-full-greek', '1'); else localStorage.removeItem('reader-full-greek'); } catch {}
  }
  function evenGreek() {
    if (!b || typeof document === 'undefined') return;
    const body = document.querySelector<HTMLElement>('.reader-body');
    if (!body) return;
    fullGreekFits = false;
    if (!fullGreek || runningGreek || view === 'english') return;
    body.classList.add('gw-measure');
    let w = 0;
    try {
      for (const g of body.querySelectorAll<HTMLElement>('.b-gc .b-lt')) w = Math.max(w, g.getBoundingClientRect().width);
    } finally {
      body.classList.remove('gw-measure');
    }
    if (!w) return;
    w = Math.ceil(w) + 2;
    body.style.setProperty('--greek-w', `${w}px`);
    const allowed = window.innerWidth >= 961 || (view === 'greek' && window.matchMedia('(min-width: 701px) and (max-width: 960px) and (max-height: 500px)').matches);
    if (!allowed) return;
    fullGreekFits = view === 'greek' || [...body.querySelectorAll<HTMLElement>('.b-row')].every(row => {
      const english = [...row.querySelectorAll<HTMLElement>('.b-ec')].filter(ec => getComputedStyle(ec).display !== 'none');
      const gap = parseFloat(getComputedStyle(row).columnGap) || 0;
      return row.clientWidth - w - gap * english.length >= english.reduce((sum, ec) => sum + 20 * parseFloat(getComputedStyle(ec).fontSize), 0);
    });
  }
  function fitChapterNumbers() {
    const body = document.querySelector<HTMLElement>('.b-text');
    if (!body) return;
    const phone = window.innerWidth <= 700;
    const gap = phone ? parseFloat(getComputedStyle(body).getPropertyValue('--chgap')) || 4 : 12;
    const nums = [...body.querySelectorAll<HTMLElement>('.b-chn')];
    for (const n of nums) {
      n.style.removeProperty('font-size');
      n.style.removeProperty('bottom');
      let fs = parseFloat(getComputedStyle(n).fontSize);
      const room = n.parentElement!.getBoundingClientRect().left - gap - (phone ? 2 : 8);
      while (n.getBoundingClientRect().width > room && fs > 24) {
        fs = Math.max(24, fs - 2); n.style.fontSize = `${fs}px`;
      }
      while (n.getBoundingClientRect().left < (phone ? 10 : 12) && fs > 18) {
        fs--; n.style.fontSize = `${fs}px`;
      }
    }
    // A stepped-down number's line box rounds differently, which drops its
    // baseline up to 3px below the "Chapter n" line's; lift it back. Probes go
    // in, are read, and come out in three passes, so the page lays out once.
    const probe = (el: HTMLElement) => {
      const m = document.createElement('span');
      m.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline';
      el.prepend(m);
      return m;
    };
    const shown = nums.flatMap(n => {
      const chb = n.closest('.b-chh')?.querySelector<HTMLElement>('.b-chb');
      return chb && n.getClientRects().length && chb.getClientRects().length ? [{n, chb}] : [];
    });
    const pairs = shown.map(({n, chb}) => ({n, a: probe(n), b: probe(chb)}));
    const drops = pairs.map(({n, a, b}) => ({n, drop: a.getBoundingClientRect().top - b.getBoundingClientRect().top, bottom: parseFloat(getComputedStyle(n).bottom)}));
    for (const {a, b} of pairs) { a.remove(); b.remove(); }
    for (const {n, drop, bottom} of drops) if (Math.abs(drop) > 0.25) n.style.bottom = `${bottom + drop}px`;
  }
  let readerBody: HTMLElement;
  let levelData: LevelData | null = null;
  let levelRequest = 0;
  let leveledRows: LeveledRow[] = [];
  let scrollTimelineSupported = false;
  let levelSheet: HTMLStyleElement | null = null;
  let levelViewport = 0;
  let levelWidth = 0;
  let levelObserver: ResizeObserver | null = null;
  let levelFrame = 0;
  let levelResizeTimer: ReturnType<typeof setTimeout>;
  let pinFrame = 0;
  // `goal`: a place the point is brought to meanwhile, instead of being held where it is.
  let reflowPoint: { pointY: () => number; startY: number; goal?: { from: number; to: number; begun: number } } | null = null;

  let levelBook = '';
  async function loadLevel(workId: string, book: number) {
    // Back in two columns on the same book: keep the anchors.
    if (`${workId}:${book}` === levelBook) return;
    const request = ++levelRequest;
    levelData = null;
    const data = await fetchLevel(workId, book);
    if (request !== levelRequest) return;
    levelData = data;
    // Nothing will level: a cited line stays where the first jump put it.
    if (!data) citedJump = null;
    // Remembered only once loaded: after a failed fetch, coming back to two columns tries again.
    if (data) levelBook = `${workId}:${book}`;
  }

  function playLevelAnimation() {
    if (scrollTimelineSupported && leveledRows.length) {
      levelSheet = animateLevel(leveledRows, levelSheet);
    }
  }

  // The topmost row on screen and its top, which setup puts back where it was. Rows run down the page in DOM order,
  // so bisect for the first one in view.
  function leadMark() {
    if (!readerBody) return null;
    const lines = [...readerBody.querySelectorAll<HTMLElement>('.seg-row')];
    // The first row reaching below the controls: one behind them is not what the reader is following.
    const top = readingTop();
    let lo = 0;
    let hi = lines.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (lines[mid].getBoundingClientRect().bottom <= top) lo = mid + 1;
      else hi = mid;
    }
    const el = lines[lo];
    return el ? { el, top: el.getBoundingClientRect().top } : null;
  }

  // A cited passage still being scrolled to when the anchors arrive (see onMount). Landed on by the setup that levels
  // the rows; dropped by the reader taking over, by a book with no anchors, or after CITED_WAIT at the latest.
  let citedJump: HTMLElement | null = null;
  const CITED_WAIT = 10000;
  function holdCitation(el: HTMLElement) {
    citedJump = el;
    setTimeout(() => { if (citedJump === el) citedJump = null; }, CITED_WAIT);
  }
  // The reader taking over the scroll (wheel, touch, keys, or a press such as on the scrollbar) drops a cited jump
  // still in flight, and a scroll ends the word panel's pin, whose steps would otherwise scroll back against it.
  const SCROLL_KEYS = new Set([' ', 'PageUp', 'PageDown', 'Home', 'End', 'ArrowUp', 'ArrowDown']);
  const onSheet = () => !!popup && sheetScreen();      // the phone's sheet keeps every touch to itself (sheet-swipe.ts)
  const onPanel = (e: Event) => e.target instanceof Element && !!e.target.closest('.b-side');
  const panelScrolls = () => { const body = document.querySelector('.b-side-b'); return !!body && body.scrollHeight > body.clientHeight; };
  const dropCitedJump = (e: Event) => {
    if (e.type !== 'touchmove') citedJump = null;
    const scrolls = e.type === 'wheel'
      // A finger on the word panel scrolls the panel (b.css keeps that from the page), or the page if it moves on a
      // panel with nothing to scroll.
      || (e.type === 'touchstart' && !onPanel(e)) || (e.type === 'touchmove' && onPanel(e) && !onSheet() && !panelScrolls())
      // A key the page handled itself (Space opening the word panel), or one typed or pressed on a control, is no scroll.
      || (e instanceof KeyboardEvent && SCROLL_KEYS.has(e.key) && !e.defaultPrevented
        && !(e.target instanceof Element && e.target.closest('input, textarea, select, button, a, [contenteditable], [role="button"], .tok')));
    if (scrolls) { stopGlide(); toReveal = null; }
    if (scrolls && reflowPoint) {
      // The page has not reported this scroll yet: stamp it, so the rebuild waits for the gesture to end.
      lastScrollAt = performance.now();
      cancelAnimationFrame(pinFrame);
      pinFrame = 0;
      reflowPoint = null;
      playLevelAnimation();
      scheduleEven();
    }
  };
  const takeoverEvents = ['wheel', 'touchstart', 'touchmove', 'keydown', 'pointerdown'] as const;

  // Content that changes height after setup (a figure or sidenote rendered late, a web font arriving) leaves the
  // slide's ends wrong: watch each levelled column's content and rebuild when its height changes.
  let contentObserver: ResizeObserver | null = null;
  let contentTimer: ReturnType<typeof setTimeout>;
  // Heights at setup, measured in the same task as setup itself: anything that renders before the observer's first
  // report still counts as a change.
  const contentHeights = new Map<Element, number>();
  function watchContent() {
    if (typeof ResizeObserver === 'undefined') return;
    contentObserver ??= new ResizeObserver(entries => {
      let changed = false;
      for (const { target } of entries) {
        const height = target.getBoundingClientRect().height;
        const before = contentHeights.get(target);
        contentHeights.set(target, height);
        if (before !== undefined && Math.abs(height - before) > 1) changed = true;
      }
      if (changed) {
        clearTimeout(contentTimer);
        contentTimer = setTimeout(scheduleEven, 120);
      }
    });
    contentHeights.clear();
    if (!leveledRows.length || !readerBody) return;
    // The body too: a sidenote or anything else that moves the rows without changing a column's height.
    const watched: Element[] = [readerBody];
    for (const { lead, follower } of leveledRows) {
      for (const column of [lead, follower]) {
        const content = column.querySelector(':scope > .lc-content');
        if (content) watched.push(content);
      }
    }
    for (const el of watched) {
      contentHeights.set(el, el.getBoundingClientRect().height);
      contentObserver.observe(el);
    }
  }

  // What the current rows were levelled for: a change in any of these makes them stale at once.
  let leveledFor: unknown[] = [];

  function setupColumns(scriptDrive = reflowPoint !== null) {
    if (citedJump && !citedJump.isConnected) citedJump = null;
    const mark = scriptDrive || citedJump ? null : leadMark();
    // A pair of linked words slid level (bringLevel) is no part of the layout.
    const putBack = slide.active ? slide.lift() : null;
    // Before clearing: an unlevelled .lc-content has no box, and its size change must not read as new content.
    contentObserver?.disconnect();
    // This setup measures afresh: a rebuild queued for an earlier content change is not needed.
    clearTimeout(contentTimer);
    clearLevel(leveledRows);
    leveledRows = [];
    // Kept whether or not anything levels, so a phone's bars sliding never rebuild (see onLevelResize).
    levelViewport = levelViewportHeight();
    levelWidth = window.innerWidth;
    // Rows whose columns stack are skipped in setupLevel.
    if (readerBody && levelEnabled && view === 'both' && Array.isArray(levelAnchors)) {
      // The root's client height is the small viewport on phones: it does not change as the browser's bars
      // slide in and out, so the slide is not rebuilt mid-scroll.
      leveledRows = setupLevel(readerBody, levelAnchors, levelViewport, levelInset());
    }
    leveledFor = [view, levelEnabled, levelAnchors];
    watchContent();
    if (citedJump && !scriptDrive && leveledRows.length) {
      // The smooth scroll to a cited line aimed at where it was before the rows changed height: land on it now.
      centreOn(citedJump);
      citedJump = null;
    } else if (mark?.el.isConnected) {
      const moved = mark.el.getBoundingClientRect().top - mark.top;
      if (Math.abs(moved) > 0.5) window.scrollBy({ top: moved, behavior: 'instant' });
    }
    if (!leveledRows.length) {
      levelSheet?.remove();
      levelSheet = null;
    } else if (scrollTimelineSupported && !scriptDrive) {
      playLevelAnimation();
    } else {
      updateLevel(leveledRows);
    }
    if (putBack) {
      putBack();
      // While the word panel's reflow is still under way, pinAcrossReflow does this at its end.
      if (!scriptDrive && held) bringLevel(true);
    }
  }

  // When the page last scrolled: setup's place-keeping scrollBy would stop a fling dead, so it waits for a pause.
  let lastScrollAt = 0;
  function onLevelScroll() {
    lastScrollAt = performance.now();
    // The scroll timeline drives the follower on supported browsers.
    // Placement and reflow update it synchronously while the animation is off.
    if (scrollTimelineSupported || !leveledRows.length || levelFrame) return;
    levelFrame = requestAnimationFrame(() => {
      levelFrame = 0;
      updateLevel(leveledRows);
    });
  }

  function onLevelResize() {
    // A phone's bars sliding in or out resize the window without changing the layout.
    if (window.innerWidth === levelWidth && levelViewportHeight() === levelViewport) return;
    clearTimeout(levelResizeTimer);
    levelResizeTimer = setTimeout(scheduleEven, 120);
  }

  let evenScheduled = false;
  // The arguments declare the reactive dependencies. Measure the level columns
  // after full-Greek sizing and chapter number fitting have settled.
  function scheduleEven(..._deps: unknown[]) {
    if (!mounted || evenScheduled) return;
    // Rows levelled for another view, translation, or setting are cleared at once, not after the scroll.
    if (leveledRows.length && [view, levelEnabled, levelAnchors].some((x, i) => x !== leveledFor[i])) {
      const mark = leadMark();
      contentObserver?.disconnect();
      clearLevel(leveledRows);
      leveledRows = [];
      levelSheet?.remove();
      levelSheet = null;
      // Rows above grow back to full height: keep the reader's line where it was, unless the page is still moving
      // (a correction would stop a fling) or a word-panel pin or cited jump owns the scroll.
      const moved = mark?.el.isConnected ? mark.el.getBoundingClientRect().top - mark.top : 0;
      const owned = performance.now() - lastScrollAt < 150 || reflowPoint || citedJump;
      if (!owned && Math.abs(moved) > 0.5) window.scrollBy({ top: moved, behavior: 'instant' });
    }
    const levelApplies = levelEnabled && view === 'both' && Array.isArray(levelAnchors);
    const since = performance.now() - lastScrollAt;
    // Only levelling waits for the scroll to pause; everything else lays out at once.
    if (levelApplies && since < 150) {
      clearTimeout(levelResizeTimer);
      levelResizeTimer = setTimeout(scheduleEven, 160 - since);
      return;
    }
    evenScheduled = true;
    tick().then(async () => {
      if (b) {
        evenGreek();
        await tick();
        fitChapterNumbers();
      }
      evenScheduled = false;
      setupColumns();
      // The Greek's one tab stop follows it back into view.
      if (b && readerBody && !readerBody.querySelector('.b-gc .tok[tabindex="0"]')) rove(visibleToks()[0] ?? null);
    });
  }
  // Wire the shell's head (B) to the reader's state.
  let unHead: (() => void) | null = null;
  function bHead() {
    const onClick = (e: MouseEvent) => {
      const t = e.target as HTMLElement | null;
      const v = t?.closest<HTMLElement>('[data-reader-view]')?.dataset.readerView;
      if (v === 'greek' || v === 'both' || v === 'english') { setView(v); return; }
      if (t?.closest('[data-reader-picker]')) { togglePicker(); return; }
      // A click outside an open menu (and outside its own button) closes it.
      if (t?.closest('.b-menu, .b-new, [data-aa]')) return;
      if (pickerOpen) pickerOpen = false;
      if (settingsOpen) closeSettings();
    };
    const onClose = () => { pickerOpen = false; };
    const onResize = () => { vw = window.innerWidth; updateChapterContext(); if (pickerOpen) placeMenu('[data-reader-picker]'); if (settingsOpen) placeMenu('[data-aa]'); if (showLevelNotice) placeNotice(); };
    document.addEventListener('click', onClick);
    const onVisibility = () => { headAway = !!document.querySelector('.b-rh.b-rh-away'); updateChapterContext(); if (spyArmed) setupScrollSpy(); };
    // The shell may hide the bar before the reader mounts, and it slides: place the notice again once it stops.
    headAway = !!document.querySelector('.b-rh.b-rh-away');
    const head = document.querySelector('.b-rh');
    const onHeadMoved = (e: Event) => { if (e.target === head && showLevelNotice) placeNotice(); };
    head?.addEventListener('transitionend', onHeadMoved);
    // The bar's own menus (Book, Reading view, Contents) open over the notice: it steps aside meanwhile.
    const readHeadMenu = () => { headMenuOpen = !!head?.querySelector('details[open], [aria-expanded="true"]'); };
    const headMenus = new MutationObserver(readHeadMenu);
    if (head) headMenus.observe(head, { subtree: true, attributes: true, attributeFilter: ['open', 'aria-expanded'] });
    readHeadMenu();
    window.addEventListener('reader-head-visibility', onVisibility);
    window.addEventListener('close-settings', onClose);
    window.addEventListener('resize', onResize);
    unHead = () => {
      document.removeEventListener('click', onClick);
      window.removeEventListener('reader-head-visibility', onVisibility);
      head?.removeEventListener('transitionend', onHeadMoved);
      headMenus.disconnect();
      window.removeEventListener('close-settings', onClose);
      window.removeEventListener('resize', onResize);
    };
  }
  // Extra reader faces load only when picked or restored.
  const GFONTS: [GFont, string, string][] = [
    ['literata', 'Literata', 'Literata'],
    ['gentium', 'Gentium', '"Gentium Book Plus"'],
    ['cardo', 'Cardo', 'Cardo'],
  ];
  const EFONTS: [EFont, string, string][] = [
    ['gentium', 'Gentium', '"Gentium Book Plus"'],
    ['literata', 'Literata', 'Literata'],
    ['garamond', 'EB Garamond', '"EB Garamond"'],
  ];
  const GFONT_KEY = 'reader-gfont';
  const EFONT_KEY = 'reader-efont';
  let gfont: GFont = 'gentium';
  let efont: EFont = 'gentium';
  function loadReaderFace(face: 'cardo' | 'garamond') {
    // A host that serves the faces itself names them on its own stylesheet
    // link (data-reader-font="cardo garamond"); then nothing is fetched here.
    if (document.querySelector(`link[data-reader-font~="${face}"]`)) return;
    const l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = face === 'cardo'
      ? 'https://fonts.googleapis.com/css2?family=Cardo:ital,wght@0,400;0,700;1,400&display=swap'
      : 'https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&display=swap';
    l.dataset.readerFont = face;
    document.head.append(l);
  }
  function setGFont(f: GFont) {
    gfont = f;
    try { if (f === 'gentium') localStorage.removeItem(GFONT_KEY); else localStorage.setItem(GFONT_KEY, f); } catch {}
    if (f === 'cardo') loadReaderFace(f);
    const fam = GFONTS.find((g) => g[0] === f)![2];
    document.fonts?.load(`${f === 'literata' ? 300 : 400} 19px ${fam}`, 'αβγ').then(() => scheduleEven()).catch(() => {});
  }
  function setEFont(f: EFont) {
    efont = f;
    try { if (f === 'gentium') localStorage.removeItem(EFONT_KEY); else localStorage.setItem(EFONT_KEY, f); } catch {}
    if (f === 'garamond') loadReaderFace(f);
    const fam = EFONTS.find((e) => e[0] === f)![2];
    document.fonts?.load(`${f === 'literata' ? 300 : 400} 19px ${fam}`, 'Abc').then(() => scheduleEven()).catch(() => {});
  }
  // The word panel on a desktop (R-R7): beside the text, which keeps the
  // English in view ('push', the default), or over it ('over').
  const WP_KEY = 'reader-word-panel';
  let wpOver = false;
  function setWp(over: boolean) {
    wpOver = over;
    try { if (over) localStorage.setItem(WP_KEY, 'over'); else localStorage.removeItem(WP_KEY); } catch {}
  }
  // The width bands B's menus follow: upright phone ≤700, sideways 701–960.
  let vw = typeof window === 'undefined' ? 1440 : window.innerWidth;
  // B's menus: Aa (settingsOpen) and the translation picker.
  let pickerOpen = false;
  let menuAt = { top: 68, right: 12 };
  function placeMenu(sel: string) {
    const headBottom = readingTop();
    const btn = document.querySelector(sel)?.getBoundingClientRect();
    menuAt = {
      top: Math.round(headBottom + 8),
      right: Math.max(12, Math.round(window.innerWidth - (btn?.right ?? window.innerWidth - 12))),
    };
  }
  function togglePicker() {
    if (!pickerOpen) { vw = window.innerWidth; placeMenu('[data-reader-picker]'); closeSettings(); }
    pickerOpen = !pickerOpen;
  }
  // Translation choice in B's picker: one to read, and maybe one beside it.
  // On the live state, a pair is trans='compare' with compareLeft/Right.
  $: primaryId = trans === 'compare' ? compareLeft : trans;
  $: besideId = trans === 'compare' ? compareRight : '';
  function pickPrimary(id: string) {
    if (trans === 'compare') {
      if (id === compareRight) compareRight = compareLeft;
      compareLeft = id;
      saveCompare();
      setTrans('compare');
    } else setTrans(id);
  }
  function pickBeside(id: string) {
    if (!id) { setTrans(primaryId); return; }
    compareLeft = primaryId;
    compareRight = id;
    saveCompare();
    setTrans('compare');
  }
  // "Martin Ostwald (Bobbs-Merrill, 1962)" → who, and publisher with year.
  const whoOf = (name: string) => /^(.*?)\s*\(/.exec(name)?.[1] ?? name;
  const pubOf = (name: string) => /\((.*)\)\s*$/.exec(name)?.[1] ?? '';
  // The book head's English line: who, year — both when two are shown.
  $: englishLine = view === 'greek' ? '' : (trans === 'compare' ? [compareLeft, compareRight] : [trans])
    .map((id) => transById(id)).filter(Boolean)
    .map((t) => [whoOf(t!.name), yearOf(t!.name)].filter(Boolean).join(', ')).join(' and ');
  // The Greek book letter beside the Greek title: from the book's own label
  // (Roman, Arabic, or already Greek, as the Metaphysics' are).
  const GREEK_NUM = ['', 'Α', 'Β', 'Γ', 'Δ', 'Ε', 'Ζ', 'Η', 'Θ', 'Ι', 'Κ', 'Λ', 'Μ', 'Ν', 'Ξ', 'Ο', 'Π', 'Ρ', 'Σ', 'Τ', 'Υ'];
  function greekBookLetter(label: string): string {
    if (/[Ͱ-Ͽ]/.test(label)) return label;
    let n = Number(label);
    if (!Number.isInteger(n)) {
      const R: Record<string, number> = { I: 1, V: 5, X: 10, L: 50 };
      n = 0;
      for (let i = 0; i < label.length; i++) {
        const v = R[label[i]] ?? NaN, next = R[label[i + 1]] ?? 0;
        n += v < next ? -v : v;
      }
    }
    return GREEK_NUM[n] ?? '';
  }
  // A chapter head's title: the work's own (chapter-titles.json), else the
  // shown translation's (Ostwald heads his chapters), else the default one's.
  // Arguments, not scope: a legacy-mode template re-runs a call only when
  // something named in it changes.
  function chapterTitleB(ch: string | null, shown: string, v: View): { text: string; fn: string } {
    if (!ch) return { text: '', fn: '' };
    if (chapterTitles[ch]) return { text: chapterTitles[ch], fn: '' };
    const own = v !== 'greek' ? importChapterTitle(shown, ch) : '';
    if (own) return { text: own, fn: fnTransIds.has(shown) ? shown : '' };
    return { text: titleText(defaultTrans ? importChapterTitle(defaultTrans, ch) : ''), fn: '' };
  }
  // B's line numbers: a segment opens on its column ("1094a", red), line 1
  // reads as the column; other lines as the live reader numbers them.
  // A running-Greek chit: the column letter and the line, as cited ("a5", "b10").
  function chitLabel(column: string, line: RLine): string {
    return nonBekker ? lineRef(line.n, line.sub) : `${column.slice(-1)}${lineRef(line.n, line.sub)}`;
  }
  // An empty line that ends its column (Prior Analytics 30b40) prints no number:
  // it is a sliver of a line, and its number would lie on the next column's label.
  function lineLabel(column: string, line: RLine, first: boolean, last?: RLine): string {
    if (line.cont || (b && last && !line.text.trim() && line.n === last.n && line.sub === last.sub)) return '';
    if (!b || nonBekker) return showLineNum(line.n, line.sub);
    if (first || (line.n === 1 && !line.sub)) return `${column}${line.n === 1 && !line.sub ? '' : lineRef(line.n, line.sub)}`;
    return showLineNum(line.n, line.sub);
  }
  // Keyboard word lookup (R-A4): one tab stop into the Greek (roving
  // tabindex), arrows step a word, Enter or Space opens the panel on it.
  function visibleToks(): HTMLElement[] {
    return [...document.querySelectorAll<HTMLElement>('.reader-body .b-gc .tok')]
      .filter((t) => t.offsetParent !== null);
  }
  function rove(el: HTMLElement | null, focus = false) {
    if (!el) return;
    document.querySelectorAll<HTMLElement>('.reader-body .tok[tabindex="0"]').forEach((t) => { if (t !== el) t.tabIndex = -1; });
    el.tabIndex = 0;
    if (focus) el.focus();
  }
  function onTextKey(e: KeyboardEvent) {
    if (!b) return;
    const tok = (e.target as HTMLElement | null)?.closest?.<HTMLElement>('.tok');
    if (!tok) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      const toks = visibleToks();
      const i = toks.indexOf(tok) + (e.key === 'ArrowRight' ? 1 : -1);
      if (i < 0 || i >= toks.length) return;
      e.preventDefault();
      rove(toks[i], true);
    } else if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      tok.click();
    }
  }
  // "← Previous word" / "Next word →" in the panel.
  function stepWord(d: number) {
    const toks = visibleToks();
    const cur = document.querySelector<HTMLElement>('.reader-body .tok.active');
    const next = toks[(cur ? toks.indexOf(cur) : -1) + d];
    if (!next) return;
    next.click();
    rove(next);
    if (!sheetScreen()) next.scrollIntoView({ block: 'nearest' });     // over the sheet, onSheetSettled sees to it
  }
  // Where the open word stands: "Book I, chapter 1 · 1094a1".
  function wordPlace(el: HTMLElement): string {
    const line = el.closest('.greek-line, tr[id]') as HTMLElement | null;
    const c = line ? anchorCite(line.id.replace(/-c$/, '')) : null;
    const cite = c ? citeLabelOf(workMeta, c) : '';
    const ch = (el.closest('.seg-row') as HTMLElement | null)?.dataset.chapter ?? '';
    const where = ch ? (bookLabel ? `${bookLabel}, chapter ${ch}` : `Chapter ${ch}`) : bookLabel;
    return [where, cite].filter(Boolean).join(' · ');
  }
  let popupPlace = '';
  // The head's live parts (the shell draws the head; the reader owns the state).
  function syncHead(v: View, tr: string, l: string, r: string, aa: boolean, pk: boolean, ctx: { n: string; title: string }) {
    if (!b || typeof document === 'undefined') return;
    document.querySelectorAll<HTMLElement>('[data-reader-view]').forEach((btn) =>
      btn.setAttribute('aria-pressed', String(btn.dataset.readerView === v)));
    const viewLabel = document.querySelector('[data-view-label]');
    if (viewLabel) viewLabel.textContent = v[0].toUpperCase() + v.slice(1);
    const picker = document.querySelector<HTMLElement>('[data-reader-picker]');
    if (picker) {
      const p = transById(tr === 'compare' ? l : tr);
      const q = tr === 'compare' ? transById(r) : null;
      const label = picker.querySelector('[data-label]');
      if (label) label.textContent = `${p?.short ?? ''}${q ? ` and ${q.short}` : ''}`;
      picker.setAttribute('aria-expanded', String(pk));
    }
    document.querySelector('[data-aa]')?.setAttribute('aria-expanded', String(aa));
    const ctxEl = document.querySelector<HTMLElement>('[data-reader-context]');
    if (ctxEl) {
      const nEl = ctxEl.querySelector('[data-ctx-n]');
      if (nEl) nEl.textContent = ctx.n ? `Chapter ${ctx.n}` : '';
      window.dispatchEvent(new CustomEvent('reader-head-fit'));
    }
  }
  let ctxB = { n: '', title: '' };
  let mounted = false;
  $: if (mounted) syncHead(view, trans, compareLeft, compareRight, settingsOpen, pickerOpen, ctxB);
  // Only where it can apply: the site's two-column view.
  $: if (mounted && view === 'both') loadLevel(work, bookNum);
  $: if (mounted) scheduleEven(view, trans, compareLeft, compareRight, fsScale, lhScale, colScale, gfont, efont, !!popup, wpOver, fullGreek, runningGreek, bookNum, enrichedSegments, greekTrack, levelEnabled, levelAnchors);

  $: fsGreek = (FS_GREEK_BASE * fsScale).toFixed(3);
  $: fsEng   = (FS_ENG_BASE   * fsScale).toFixed(3);
  $: lhGreek = (LH_GREEK_BASE * lhScale).toFixed(3);
  $: lhEng   = (LH_ENG_BASE   * lhScale).toFixed(3);

  // A notice under Aa about Level columns, for a month after it shipped (John, 2026-12-06): until the reader
  // dismisses it or opens Aa, wherever the setting applies and the bar is in view.
  const LEVEL_NOTICE_KEY = 'reader-level-notice';
  const LEVEL_NOTICE_END = Date.UTC(2027, 0, 6);
  let levelNoticeSeen = true;  // until onMount has read the storage
  let headAway = false;
  let headMenuOpen = false;
  let noticeAt = { top: 68, right: 12, arrow: 14 };
  $: showLevelNotice = (linksNoticeDue || levelNoticeDue) && !settingsOpen && !headAway && !headMenuOpen;
  $: noticeText = `New in Aa: ${[linksNoticeDue && LINKS_SHORT, levelNoticeDue && 'Level columns'].filter(Boolean).join(', ')}`;
  $: if (showLevelNotice) placeNotice();
  function placeNotice() {
    const btn = document.querySelector('[data-aa]')?.getBoundingClientRect();
    if (!btn) return;
    const right = Math.max(12, Math.round(window.innerWidth - btn.right));
    // The arrow points at the button's middle.
    noticeAt = { top: Math.round(btn.bottom + 10), right, arrow: Math.round(window.innerWidth - right - (btn.left + btn.width / 2) - 7) };
  }
  function dismissLevelNotice() {
    levelNoticeSeen = true;
    try { localStorage.setItem(LEVEL_NOTICE_KEY, '1'); } catch {}
  }
  function closeLevelNotice() {
    dismissNotice();
    document.querySelector<HTMLElement>('[data-aa]')?.focus();
  }

  // ── Greek–English word links ─────────────────────────────────────────────
  // Off until the reader turns them on (Aa). With them off, or in a translation without them, nothing here runs
  // and the text is drawn exactly as before. Pointing at a word lights its partners; the first tap or click on a
  // Greek word holds the light and the second opens the dictionary (John, 5 Dec 2026).
  const LINKS_KEY = 'reader-word-links';
  const LINKS_SHORT = 'Word links';
  const LINKS_LONG = 'Greek–English word links';
  let linksEnabled = false;
  function saveLinks() {
    try { if (linksEnabled) localStorage.setItem(LINKS_KEY, '1'); else localStorage.removeItem(LINKS_KEY); } catch {}
  }
  const linksAbout = `${(import.meta.env?.BASE_URL ?? '/').replace(/\/$/, '')}/word-links/`;
  let linkData: WordLinkData | null = null;
  let linksFailed = false;
  let links: WordLinks | null = null;
  // The translation on screen that has links for this book: in Compare, whichever column shows it.
  $: linkTrans = b ? (trans === 'compare' ? [compareLeft, compareRight] : [trans]).find((id) => transById(id)?.wordLinks?.includes(bookNum)) ?? '' : '';
  $: linksOffered = !!linkTrans && view === 'both';
  $: linksWanted = mounted && linksOffered && linksEnabled;
  $: if (linksWanted) loadLinks(work, linkTrans, bookNum);
  $: linksOn = linksWanted && linkData?.translation === linkTrans && linkData.book === bookNum;
  let linksAsked = '';
  async function loadLinks(w: string, id: string, n: number) {
    const key = `${w}:${id}:${n}`;
    if (linksAsked === key && !linksFailed) return;
    linksAsked = key;
    linksFailed = false;
    const data = await fetchWordLinks(w, id, n);
    if (linksAsked !== key) return;
    linkData = data;
    linksFailed = !data;
  }
  const linkHtml = (html: string, id: string, on: boolean) => on && id === linkTrans ? wrapWords(html) : html;
  // Redrawn text is new elements: read them again.
  $: if (mounted) indexLinks(linksOn, linkData, linkTrans, displaySegments, engMarks);
  let linksIndex = 0;
  async function indexLinks(on: boolean, data: WordLinkData | null, ..._deps: unknown[]) {
    const mine = ++linksIndex;
    releaseLight(true);
    links = null;
    if (!on || !data) return;
    await tick();
    if (mine !== linksIndex || !readerBody) return;
    links = new WordLinks(readerBody, data);
  }

  let held = false;                  // by a tap or click; pointing alone holds nothing
  let spoken = '';
  let edge: { up: boolean; text: string; left: number; at: number } | null = null;
  let edgeEl: HTMLElement | null = null;
  // A Greek word with no English of its own (τε, 1094a1) would light alone and say nothing: the note stands where
  // the arrow would, at the foot of the English, away from the word.
  let alone: { text: string; left: number; at: number } | null = null;
  let edgeFrame = 0;
  let hoverTimer: ReturnType<typeof setTimeout> | undefined;
  let still: { x: number; y: number } | null = null;   // after the arrow's jump: the light stays until the pointer moves
  function light(el: HTMLElement, hold: boolean) {
    clearTimeout(hoverTimer);
    links?.show(el);
    held = hold;
    if (hold) { spoken = links?.spoken() ?? ''; bringLevel(); }
    placeEdge();
  }
  // A tap or click whose partner is far away (out of sight, behind the phone's word panel, or more than FAR lines from
  // level) slides the partner's column until the two are level; the tapped word does not move (John, 25 Dec 2026).
  // Pointing alone never does. Where the column cannot slide that far nothing moves, and the arrow is there.
  const FAR = 3.5;     // half a line, because the columns mostly stand whole lines apart
  const slide = new WordSlide(() => scrollTimelineSupported, () => { if (links?.lit) placeEdge(); },
    (on) => readerBody?.toggleAttribute('data-wl-slid', on));
  // The word panel is a sheet over the foot of the page on a phone (b.css), and beside the text on anything wider.
  const sheetScreen = () => b && window.innerWidth <= 700;
  function linksBottom() {
    // Its height, not its box: a finger may be dragging it.
    const sheet = popup && sheetScreen() ? document.querySelector<HTMLElement>('.b-side')?.offsetHeight : undefined;
    return window.innerHeight - (sheet ?? 0);
  }
  // What the way out depends on: where the column's chapter begins and ends, and when the tapped word leaves.
  function slidePlan(boxes: HTMLElement[], offset: number, source: DOMRect) {
    const scroll = window.scrollY;
    const last = boxes[boxes.length - 1];
    const lastCol = last.closest<HTMLElement>('.greek-col, .english-col, .overlay-col')!;
    // A phone's bars slide away as it scrolls: plan for the tallest window, and a little over.
    const full = Math.max(window.innerHeight, window.outerHeight && vw <= 700 ? Math.min(window.outerHeight, window.innerHeight + 120) : 0);
    const spare = vw <= 700 ? 24 : 0;
    // The chapter's top shows once it is below the bar, which is there whenever the page is scrolled up.
    const top = boxes[0].closest('.seg-row')!.getBoundingClientRect().top + scroll + spare - (headAway ? 0 : readingTop());
    const follower = leveledRows.find(({ follower }) => follower === lastCol);
    const end = (follower ? lastCol : lastCol.parentElement!).getBoundingClientRect().bottom + scroll;
    const bottom = end - full - spare;
    let slack: number;
    if (follower) {
      // Level columns may take the Greek further down yet before the end: count the blank at its least.
      const { curve } = follower;
      const lowest = Math.max(curveAt(curve, bottom), ...curve.s.filter((s) => s > bottom).map((s) => curveAt(curve, s)));
      slack = levelBoxHeight(follower) - follower.followerHeight - lowest;
    }
    else {
      const text = document.createRange();
      text.selectNodeContents(last);
      slack = end - scroll - (text.getBoundingClientRect().bottom - slide.now(last));
    }
    // Level columns moves the Greek as the page scrolls. The Greek slid makes up for it; the English slid goes along.
    const greek = follower ?? leveledRows.find(({ row }) => row === lastCol.parentElement);
    const sign = follower ? -1 : 1;
    const sway = greek && { at: (s: number) => sign * curveAt(greek.curve, s), knots: greek.curve.s };
    return planSlide({ offset, scroll, top, bottom, slack: slack - 8, sway,
      leaveUp: window.innerHeight - source.top, leaveDown: source.bottom - readingTop() });
  }
  /** `again`: the text was laid out afresh under a pair already level. */
  function bringLevel(again = false) {
    const partner = links?.nearest();
    if (!links?.lit || !partner || !readerBody) return;
    const COLUMN = '.greek-col, .english-col, .overlay-col';
    const own = links.lit.source.closest<HTMLElement>(COLUMN), other = partner.closest<HTMLElement>(COLUMN);
    if (!own || !other || own === other) return;
    const source = firstLine(links.lit.source);
    // The word itself may be behind the word panel it has opened: the pair stays level there.
    if (again && (source.bottom <= readingTop() || source.top >= window.innerHeight)) { slide.release(); return; }
    // The tapped word's own column may be slid already, or on its way home: it stops where it is.
    const near = slide.active ? slidingBoxes(readerBody, own) ?? [] : [];
    const ownNow = near.length ? slide.now(near[0]) : 0;
    if (Math.abs(ownNow) >= 0.5) slide.move(near, slidePlan(near, ownNow, source) ?? [[window.scrollY, ownNow]], { still: true });
    const boxes = slidingBoxes(readerBody, other);
    if (!boxes?.length) return;
    const target = firstLine(partner);
    const now = slide.now(boxes[0]), rest = slide.rest(boxes[0]);
    const gap = source.top + source.height / 2 - (target.top + target.height / 2);
    const at = target.top - now + rest;
    const seen = at + target.height > readingTop() && at < linksBottom();
    // The English's own lines: a Greek line's height is part padding.
    const english = links.lit.source.classList.contains('tok') ? partner : links.lit.source;
    const line = parseFloat(getComputedStyle(english).lineHeight) || source.height * 1.3;
    if (!again && seen && Math.abs(gap + now - rest) <= FAR * line) return;
    const knots = slidePlan(boxes, now + gap, source);
    if (knots) slide.move(boxes, knots);
    else if (!seen || again) slide.move(boxes, []);
  }
  // ── Where the page goes after a tap (John, 26 Dec 2026) ── The word panel must not cover the word that opened it,
  // and a match its column could not slide to is scrolled to instead. One movement, and none when all is in sight.
  /** A word's first line, wherever the page is scrolled to. */
  function placed(el: HTMLElement): Placed {
    const scroll = window.scrollY;
    const { top, height } = firstLine(el);
    const column = el.closest<HTMLElement>('.greek-col, .english-col, .overlay-col');
    const box = column && slidingBox(column);
    const curve = leveledRows.find(({ follower }) => follower === column)?.curve;
    const own = (s: number) => (curve ? curveAt(curve, s) : 0);
    const still = top + scroll - own(scroll) - (box ? slide.now(box) : 0);
    return { height, at: (s) => still - s + own(s) + (box ? slide.restAt(box, s) : 0) };
  }
  const maxScroll = () => document.documentElement.scrollHeight - levelViewportHeight();
  /** The scroll position that shows a tapped word, and its match where both fit, and where on the screen the word is then; null to stay. */
  function tapTarget(word: HTMLElement): { to: number; y: number } | null {
    const scroll = window.scrollY;
    const top = readingTop(), bottom = linksBottom();
    const match = links?.lit?.source === word && (slide.moving || links.away(top, bottom)) ? links.nearest() : null;
    const max = maxScroll();
    const line = placed(word);
    const to = tapScroll(line, match && placed(match), { scroll, max, top, bottom, spare: parseFloat(getComputedStyle(word).lineHeight) || 28 });
    return to === null ? null : { to, y: line.at(to) };
  }
  const GLIDE = 320;     // as long as a column's slide
  const eased = (t: number) => (t >= 1 ? 1 : t * t * (3 - 2 * t));
  const lessMotion = () => !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let glideFrame = 0;
  function stopGlide() { if (glideFrame) cancelAnimationFrame(glideFrame); glideFrame = 0; }
  function showTapped(word: HTMLElement) {
    if (!word.isConnected) return;        // the reader closed before this was reached
    // The panel's own movement is still under way, for another word: it turns to this one.
    if (reflowPoint) { pinAcrossReflow(word, true); return; }
    stopGlide();
    const to = tapTarget(word)?.to;
    if (to === undefined) return;
    suppressArmUntil = Date.now() + 800;
    const from = window.scrollY, begun = performance.now();
    if (lessMotion()) { window.scrollTo({ top: to, behavior: 'instant' }); placeEdge(); return; }
    const step = () => {
      const t = eased((performance.now() - begun) / GLIDE);
      window.scrollTo({ top: from + (to - from) * t, behavior: 'instant' });
      glideFrame = t < 1 ? requestAnimationFrame(step) : 0;
      if (!glideFrame) placeEdge();
    };
    glideFrame = requestAnimationFrame(step);
    placeEdge();
  }
  // The phone's sheet is as tall as what it holds, which is not known at the tap. So the tapped word waits here until the
  // sheet has its height, and is then brought clear in one movement. The reader scrolling meanwhile calls it off.
  let toReveal: HTMLElement | null = null;
  function onSheetSettled() {
    const word = toReveal;
    toReveal = null;
    if (!popup) return;
    if (word) showTapped(word);
    placeEdge();
  }
  function releaseLight(atOnce = false) {
    clearTimeout(hoverTimer);
    slide.release(atOnce);
    links?.clear();
    held = false; still = null; spoken = ''; edge = null; edgeEl = null; alone = null;
  }
  // The arrow, when every lit partner is out of sight: past the head, or below the window or the phone's word panel.
  function placeEdge() {
    const top = readingTop();
    const bottom = linksBottom();
    alone = null;
    if (links?.lit && !links.partners().length) {
      const col = links.lit.source.closest('.seg-row')?.querySelector(`:is(.english-col, .overlay-col)[data-trans="${linkTrans}"]`)?.getBoundingClientRect();
      if (col) alone = { text: links.spoken(), left: Math.max(12, Math.round(col.left)), at: window.innerHeight - bottom + 16 };
    }
    // Not while a column or the page is on its way: placed again when it stops.
    const away = slide.moving || glideFrame || reflowPoint?.goal ? null : links?.away(top, bottom);
    if (!away) { edge = null; edgeEl = null; return; }
    const col = away.el.closest('.english-col, .overlay-col, .greek-col')!.getBoundingClientRect();
    edgeEl = away.el;
    edge = { up: away.up, text: away.text, left: Math.max(12, Math.round(col.left)), at: away.up ? top + 12 : window.innerHeight - bottom + 16 };
  }
  function onLinksScroll() {
    if (!links?.lit || edgeFrame) return;
    edgeFrame = requestAnimationFrame(() => { edgeFrame = 0; if (links?.lit) placeEdge(); });
  }
  function followEdge(e: MouseEvent) {
    if (!edgeEl) return;
    clearTimeout(hoverTimer);
    still = { x: e.clientX, y: e.clientY };
    suppressArmUntil = Date.now() + 800;
    stopGlide();
    slide.release(true);
    centreOn(edgeEl);
    placeEdge();
  }
  // Pointing (a mouse or pen, never a finger). While the arrow shows, the light waits before it moves, so that
  // the way to the arrow across other words does not change it.
  const EDGE_WAIT = 450;
  function onLinksOver(e: PointerEvent) {
    if (!links || held || still || e.pointerType === 'touch' || e.buttons) return;
    clearTimeout(hoverTimer);
    const el = links.wordAt(e.target);
    if (el && links.lit?.source === el) return;
    // Between two words the light stays, and goes when the pointer rests off the text.
    const act = () => { if (held) return; if (el) light(el, false); else releaseLight(); };
    if (edge) hoverTimer = setTimeout(act, EDGE_WAIT); else if (el) act(); else hoverTimer = setTimeout(act, 120);
  }
  function onLinksLeave(e: PointerEvent) {
    if (!links || held || still || e.pointerType === 'touch') return;
    clearTimeout(hoverTimer);
    if ((e.relatedTarget as HTMLElement | null)?.closest?.('.wl-edge')) return;
    hoverTimer = setTimeout(() => { if (!held) releaseLight(); }, edge ? EDGE_WAIT : 0);
  }
  // Off the arrow and not back onto the text (out of the window, over the controls): the light goes as it would there.
  function onEdgeLeave(e: PointerEvent) {
    if (held || still || e.pointerType === 'touch' || readerBody?.contains(e.relatedTarget as Node | null)) return;
    clearTimeout(hoverTimer);
    hoverTimer = setTimeout(() => { if (!held) releaseLight(); }, EDGE_WAIT);
  }
  function onLinksMove(e: PointerEvent) {
    if (still && Math.hypot(e.clientX - still.x, e.clientY - still.y) > 6) still = null;
  }
  // A click on the text that no Greek word took (those stop it): an English word, or nothing.
  function onLinksClick(e: MouseEvent) {
    if (!links) return;
    if (window.getSelection()?.toString()) return;
    const el = links.wordAt(e.target);
    if (el && !(held && links.lit?.source === el)) { light(el, true); showTapped(el); } else releaseLight();
  }
  // The first tap or click on a Greek word: light it and stop there. False lets the dictionary open.
  function takesFirstTap(el: HTMLElement): boolean {
    if (!links?.wordAt(el)) { releaseLight(); return false; }
    const again = held && links.lit?.source === el;
    light(el, true);
    return !again && !popup;
  }
  // On the text only while links are on: a listener for clicks can make a screen reader call the whole text clickable.
  function linkPointer(node: HTMLElement, on: boolean) {
    const add = () => { node.addEventListener('pointerover', onLinksOver); node.addEventListener('pointerleave', onLinksLeave); node.addEventListener('click', onLinksClick); };
    const drop = () => { node.removeEventListener('pointerover', onLinksOver); node.removeEventListener('pointerleave', onLinksLeave); node.removeEventListener('click', onLinksClick); };
    if (on) add();
    return { update(next: boolean) { drop(); if (next) add(); }, destroy: drop };
  }
  // Outside the text a tap on nothing (the bar, the margins) puts a held light out too. Not `click`: a phone sends
  // none for a place that has nothing to press. A drag, a scroll and a press on a control are not taps on nothing.
  let pressed: { x: number; y: number } | null = null;
  function onLinksUp(e: PointerEvent) {
    const from = pressed;
    pressed = null;
    const at = e.target as Element | null;
    if (!held || !from || Math.hypot(e.clientX - from.x, e.clientY - from.y) > 10 || readerBody?.contains(at)) return;
    if (at?.closest?.('a, button, input, select, textarea, label, summary, details, aside, nav, [role], [tabindex], .b-menu, .b-new, .b-side')) return;
    releaseLight();
  }
  function onLinksKey(e: KeyboardEvent) {
    if (e.key === 'Escape' && links?.lit && !popup && !footnote && !e.defaultPrevented) releaseLight();
  }

  // ── The note at Aa about word links ── once a device, in a translation that has them. It names Level columns too
  // while that notice is due, and ending the note ends both.
  const LINKS_NOTICE_KEY = 'reader-word-links-notice';
  let linksNoticeSeen = true;  // until onMount has read the storage
  $: linksNoticeDue = b && !linksNoticeSeen && linksOffered;
  $: levelNoticeDue = b && !levelNoticeSeen && view === 'both' && !!levelAnchors?.length;
  function dismissNotice() {
    if (linksNoticeDue) {
      linksNoticeSeen = true;
      try { localStorage.setItem(LINKS_NOTICE_KEY, '1'); } catch {}
    }
    if (levelNoticeDue) dismissLevelNotice();
  }

  function closeSettings() {
    settingsOpen = false;
    window.dispatchEvent(new CustomEvent('settings-state', { detail: { open: false } }));
  }
  function openSettings() {
    if (showLevelNotice) dismissNotice();
    if (b) { vw = window.innerWidth; placeMenu('[data-aa]'); pickerOpen = false; }
    settingsOpen = true;
    window.dispatchEvent(new CustomEvent('settings-state', { detail: { open: true } }));
  }
  function saveFs() { try { localStorage.setItem(FS_KEY, String(fsScale)); } catch {} }
  function saveLh() { try { localStorage.setItem(LH_KEY, String(lhScale)); } catch {} }
  function saveColw() { try { localStorage.setItem(COLW_KEY, String(colScale)); } catch {} }
  function resetSettings() {
    fsScale = 1.0; lhScale = 1.0; colScale = 1.0; citeCopy = true; levelEnabled = levelDefault(); linksEnabled = false;
    try {
      localStorage.removeItem(FS_KEY); localStorage.removeItem(LH_KEY);
      localStorage.removeItem(COLW_KEY); localStorage.removeItem(CITE_KEY); localStorage.removeItem(LEVEL_KEY); localStorage.removeItem(LINKS_KEY);
    } catch {}
    if (b) { setGFont('gentium'); setEFont('gentium'); setWp(false); fullGreek = false; saveFullGreek(); runningGreek = false; saveRunningGreek(); }
  }

  // ── Citation shown in the controls strip ─────────────────────────────────
  // The strip is filled with the bibliographic provenance so it reads as a
  // header, not a lone toggle. The Greek source comes from the registry; the
  // translation citation from the currently-selected translation. `short` forms
  // ("Ross (1908)") sit beside the controls in bilingual view; the full forms
  // fill the otherwise-empty bar in Greek-only / English-only.
  const greekSrc = workMeta?.greekSource;
  $: selectedTrans = trans === 'compare'
    ? null
    : (translations.find(t => t.id === trans) ?? null);
  $: levelKey = selectedTrans?.slot === 'overlay' ? `overlay:${selectedTrans.id}` : selectedTrans?.slot;
  $: levelAnchors = levelKey ? levelData?.t[levelKey]?.a : undefined;
  const yearOf = (s: string) => { const m = s.match(/(\d{4})/); return m ? m[1] : ''; };
  const citeShort = (t: { short: string; name: string } | null | undefined) => {
    if (!t) return '';
    const y = yearOf(t.name);
    return y ? `${t.short} (${y})` : t.short;
  };
  // Bilingual strip: short Greek source · short translation (omit either if absent).
  $: pairText = [greekSrc?.short, citeShort(selectedTrans)].filter(Boolean).join(' · ');

  type View = 'both' | 'greek' | 'english';
  let view: View = 'both';
  async function setView(v: View) {
    view = v;
    try { localStorage.setItem('reader-view', v); } catch {}
    // The tracked anchors differ by view (Greek lines vs. whole columns), so
    // rebuild the scroll-spy once the DOM reflects the new view.
    await tick();
    if (spyArmed) setupScrollSpy();
  }

  // Print / Save-as-PDF: hand the currently-rendered view to the browser's
  // native print engine. The @media print stylesheet (global.css) strips the
  // app chrome, sets page breaks, and reveals a print-only title. We print the
  // on-screen view as-is, so Both / Greek / English all work via existing CSS.
  function printReader() {
    if (typeof window === 'undefined') return;
    window.print();
  }

  // Print a single chapter by temporarily hiding all seg-rows and chapter heads
  // that don't belong to the selected chapter, then restoring after print.
  function printSingleChapter(ch: string) {
    if (typeof window === 'undefined') return;
    const toRestore: { el: HTMLElement; was: string }[] = [];
    const hide = (el: HTMLElement) => {
      toRestore.push({ el, was: el.style.display });
      el.style.display = 'none';
    };
    document.querySelectorAll<HTMLElement>('.seg-row[data-chapter]').forEach(el => {
      if (el.dataset.chapter !== ch) hide(el);
    });
    document.querySelectorAll<HTMLElement>('.chapter-head').forEach(el => {
      const m = el.id.match(/^ch-\d+-(.+)$/);
      if (!m || m[1] !== ch) hide(el);
    });
    // Hide segments where every row was hidden (so the lone seg-ref doesn't print).
    document.querySelectorAll<HTMLElement>('.segment').forEach(seg => {
      const rows = seg.querySelectorAll<HTMLElement>('.seg-row[data-chapter]');
      if (rows.length > 0 && Array.from(rows).every(r => r.style.display === 'none')) hide(seg);
    });
    window.addEventListener('afterprint', () => {
      toRestore.forEach(({ el, was }) => { el.style.display = was; });
    }, { once: true });
    window.print();
  }

  // Print-menu dropdown state (chapter selector shown when book has > 1 chapter).
  let printMenuOpen = false;
  function togglePrintMenu(e: MouseEvent) {
    e.stopPropagation();
    if (printMenuOpen) { printMenuOpen = false; return; }
    printMenuOpen = true;
    document.addEventListener('click', () => { printMenuOpen = false; }, { once: true });
  }

  // Book label for chapter headings, the live context strip, and print —
  // multi-book works only, using the work's own numbering (Roman for EN).
  $: bookLabel = workMeta && workMeta.books > 1 ? `Book ${workBookLabel(workMeta, bookNum)}` : '';
  $: bekRange = segments.length
    ? (segments.length > 1
        ? `${segments[0].column}–${segments[segments.length - 1].column}`
        : segments[0].column)
    : '';
  // Masthead pieces (critical-edition design): author eyebrow + work title;
  // the full source citation(s) adapted to the printed view live in the footer.
  $: printCite = view === 'greek'
    ? (greekSrc?.full ? `Greek text: ${plainFull(greekSrc.full)}` : '')
    : view === 'english'
      ? (selectedTrans?.name ? `Translation: ${selectedTrans.name}` : '')
      : [greekSrc?.full ? `Greek text: ${plainFull(greekSrc.full)}` : '',
         selectedTrans?.name ? `Translation: ${selectedTrans.name}` : '']
          .filter(Boolean).join('   ·   ');

  // Segments annotated with a running currentChapter so every block — including
  // continuation blocks that don't open a new chapter — knows which chapter it
  // belongs to. Used for per-chapter print filtering via data-chapter attributes.
  $: enrichedSegments = (() => {
    let runCh = '';
    return segments.map(seg => {
      const blocks = splitSegment(seg);
      return {
        seg,
        blocks: blocks.map(b => {
          if (b.chapter) runCh = b.chapter;
          return { ...b, currentChapter: runCh } as EnrichedBlock;
        }),
      };
    });
  })();

  $: joinColumns = b && view !== 'greek' && !chapterSection && !busse;
  // Levelled columns move the Greek as one piece, so a chapter's Greek is one row, whatever its English paragraphs.
  $: wholeChapters = !!(levelEnabled && view === 'both' && Array.isArray(levelAnchors));
  $: displaySegments = joinColumns
    ? rowGroups(segments, trans === 'compare' ? [compareLeft, compareRight] : [trans], translations, wholeChapters)
        .map(group => {
          const sources = group.map(r => ({
            seg: enrichedSegments[r.segmentIndex].seg,
            block: enrichedSegments[r.segmentIndex].blocks[r.blockIndex],
            bi: r.blockIndex,
            paragraph: r.paragraph,
          }));
          const first = sources[0];
          const joinFlow = (id: string): FlowPart[] => sources.flatMap((source, i) => {
            const flow = id === engSlot?.id ? source.block.flow : (source.block.oflows[id] ?? []);
            // A joined column's link target (#col-X) is its first tick in this
            // flow, numbered 1 or not: some columns' English starts at a later
            // line. A column with no tick here gets a bare anchor (anchorless).
            const opens = source.bi === 0 && source.seg.column !== first.seg.column;
            const isTick = (p: FlowPart) => p.text === null && p.n !== null && !p.para;
            const firstTick = opens ? flow.findIndex(p => isTick(p) && !p.home) : -1;
            // A number that is not its neighbour's column's names its own (a10),
            // and so does the next one after it (b40).
            const strayed = (j: number) => isTick(flow[j]) && flow[j].n !== 1
              && (!!flow[j].home || !!flow.slice(0, j).filter(isTick).at(-1)?.home);
            const marked = flow.map((p, j) => ({ ...p, sourceColumn: p.home ?? source.seg.column,
              ...(p.n === 1 && !p.para ? { column: p.home ?? source.seg.column } : {}),
              ...(j === firstTick ? { anchor: source.seg.column } : {}),
              // A column that opens on a moved line names itself there (b3), as
              // no line 1 stands at its head to do it.
              ...((j === firstTick && source.seg.english?.moved && p.n !== 1) || strayed(j)
                ? { open: `${(p.home ?? source.seg.column).slice(-1)}${p.n}`, openRef: String(p.n) } : {}),
            }));
            // A paragraph start inside a joined row keeps its break in the English.
            const join: FlowPart = source.paragraph ? { text: null, n: null, real: false, para: true } : { text: ' ', n: null, real: false };
            return i && marked.length ? [join, ...marked] : marked;
          });
          const block: EnrichedBlock = {
            ...first.block,
            sources,
            flow: joinFlow(engSlot?.id ?? ''),
            oflows: Object.fromEntries(secondaries.map(t => [t.id, joinFlow(t.id)])),
            otables: Object.fromEntries(secondaries.map(t => [t.id, sources.flatMap(s => (s.block.otables[t.id] ?? []).map(table => ({ ...table, column: s.seg.column })))])),
            anchorless: Object.fromEntries([engSlot?.id ?? '', ...secondaries.map(t => t.id)].map(id => [id,
              sources.filter(src => src.bi === 0 && src.seg.column !== first.seg.column &&
                !(id === engSlot?.id ? src.block.flow : (src.block.oflows[id] ?? [])).some(p => p.text === null && p.n !== null && !p.para))
                .map(src => src.seg.column)])),
          };
          return { seg: first.seg, blocks: [block], key: `${first.seg.id}:${first.bi}` };
        })
    : enrichedSegments.map(s => ({ ...s, key: s.seg.id }));

  // Ordered list of distinct chapter identifiers present in the loaded book.
  // Empty-string entries (no chapter assignment yet) are filtered out.
  $: chaptersInBook = [...new Set(
    enrichedSegments.flatMap(s => s.blocks.map(b => b.currentChapter)).filter(Boolean)
  )];

  // ── Live URL tracking (aquinas.cc style) ─────────────────────────────────
  // As the reader scrolls, rewrite the location hash to the Bekker citation at
  // the top of the reading area, so any position is a citable link. Line-level
  // when the Greek column is visible (our lineation is canonical Bekker);
  // column-level in English-only view (its line numbers are interpolated
  // estimates). history.replaceState keeps this out of back-history and avoids
  // jumping the scroll. We arm the spy only on the first user scroll so an
  // opened #citation link isn't overwritten before the reader actually moves.
  let spyObserver: IntersectionObserver | null = null;
  let spyState = new Map<Element, number | null>();
  let spyArmed = false;
  let lastCite = '';
  let suppressArmUntil = 0;   // ignore scroll-events from our own programmatic scrolls
  let resizeTimer: ReturnType<typeof setTimeout> | undefined;

  function citeOf(el: Element): string | null {
    // An English section tick (chapter-section, Greek hidden) has no id.
    if (chapterSection && el.classList.contains('bk-num')) {
      return tickCite(el.closest('.segment')?.id ?? '', el.textContent ?? '');
    }
    const tick = (el as HTMLElement).dataset?.cite;
    if (tick) return tick;
    return citeOfId(el.id);
  }

  function updateHash(cite: string | null) {
    if (!cite || cite === lastCite) return;
    lastCite = cite;
    try { history.replaceState(history.state, '', `#${cite}`); } catch {}
    // Remember the last position per work so the work-switcher can resume here.
    try { localStorage.setItem(`reader-loc-${work}`, cite); } catch {}
  }

  // ── Live book/chapter context in the sticky controls strip ───────────────
  // Chapter heads scroll away with the text (they sit inside segments, so
  // CSS sticky can't carry them across segment boundaries); the strip shows
  // the label of the last chapter head above the reading line instead, so
  // the reader always knows where they are. Sampled on scroll, rAF-throttled.
  let liveChapter = '';
  let ctxRaf = 0;
  function updateChapterContext() {
    if (b) {
      // Name the chapter whose head reached 40% of the reading area.
      const line = readingTop() + 0.4 * (levelViewportHeight() - readingTop());
      const heads = [...document.querySelectorAll<HTMLElement>('.reader-body .chapter-head')];
      let at = heads[0];
      for (const h of heads) {
        if (h.getBoundingClientRect().top <= line) at = h;
        else break;
      }
      const next = { n: at?.dataset.chapter ?? '', title: at?.dataset.title ?? '' };
      if (next.n !== ctxB.n || next.title !== ctxB.title) ctxB = next;
      return;
    }
    const strip = document.querySelector('.reader-controls');
    const boundary = (strip?.getBoundingClientRect().bottom ?? 100) + 12;
    let label = '';
    for (const h of document.querySelectorAll('.chapter-head .chapter-label')) {
      if (h.getBoundingClientRect().top <= boundary) label = h.textContent?.trim() ?? '';
      else break;
    }
    liveChapter = label;
  }
  function onCtxScroll() {
    if (ctxRaf) return;
    ctxRaf = requestAnimationFrame(() => { ctxRaf = 0; updateChapterContext(); });
  }

  // The controls over the top of the screen, which the shorter column's box keeps clear of; none on a phone held
  // sideways, where the bar slides away as the reader scrolls on (ReaderShell.astro).
  function levelInset(): number {
    if (b && matchMedia('(min-width: 701px) and (max-width: 960px) and (max-height: 500px)').matches) return 0;
    return readingTop();
  }

  // The reading area starts below the sticky header AND the sticky controls
  // strip pinned beneath it, so the spy's detection band begins at the strip's bottom.
  function readingTop(): number {
    if (b) {
      const head = document.querySelector('.b-rh');
      return head?.classList.contains('b-rh-away') ? 0 : Math.round((head as HTMLElement | null)?.offsetHeight ?? 60);
    }
    const headerH = Math.round(document.querySelector('.page-header')?.getBoundingClientRect().height ?? 60);
    const ctrlBottom = document.querySelector('.reader-controls')?.getBoundingClientRect().bottom ?? 0;
    return Math.max(headerH, Math.round(ctrlBottom));
  }

  // A chapter-section jump puts the section's top exactly at the reading
  // area's top. A section is taller than the spy's band, so any of the section
  // before left showing there would be what the spy cites (#49a2 for 49.3).
  // The controls strip only sticks once the page has scrolled, so the inset is
  // measured again after the jump and the difference taken up.
  function alignSection(el: Element) {
    window.scrollTo({ top: window.scrollY + el.getBoundingClientRect().top - readingTop(), behavior: 'auto' });
    const off = el.getBoundingClientRect().top - readingTop();
    if (Math.abs(off) >= 1) window.scrollBy(0, off);
  }

  function setupScrollSpy() {
    spyObserver?.disconnect();
    spyState = new Map();
    const greekVisible = view === 'greek' || view === 'both';
    // With the Greek hidden a chapter-section work watches its English section
    // ticks, so the hash stays a section (#49a3), not a chapter (#49a).
    // Joined English rows: every tick of the shown translation, since a row's
    // only ids may lie further apart than a page jump, and the bare anchors of
    // columns with no tick. Not the rows themselves: a tall row stays in the
    // band with its top above the window and would outrank every later tick.
    const els = Array.from(document.querySelectorAll(greekVisible ? '.greek-line[id]'
      : chapterSection ? '.english-col .bk-num' : joinColumns ? '.bk-num[data-cite], .col-anchor' : '.segment[id]'));
    if (!els.length) return;
    const topInset = readingTop();
    // Detection band: a strip just below the sticky chrome. The intersecting
    // anchor highest on screen is the line currently at the top of the reading area.
    spyObserver = new IntersectionObserver((entries) => {
      for (const e of entries) spyState.set(e.target, e.isIntersecting ? e.boundingClientRect.top : null);
      let best: Element | null = null;
      let bestTop = Infinity;
      for (const [el, top] of spyState) {
        if (top != null && top < bestTop) { bestTop = top; best = el; }
      }
      if (best) updateHash(citeOf(best));
    }, { rootMargin: `-${topInset + 8}px 0px -82% 0px`, threshold: 0 });
    els.forEach((el) => spyObserver!.observe(el));
  }

  // Arm on the first genuine user scroll. Scroll events from our own
  // programmatic jumps (citation/search) fall inside the suppression window and
  // are ignored, so an opened #citation stays put until the reader moves.
  function onScrollArm() {
    if (Date.now() < suppressArmUntil) return;
    window.removeEventListener('scroll', onScrollArm);
    spyArmed = true;
    setupScrollSpy();
  }

  function onResize() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { if (spyArmed) setupScrollSpy(); }, 200);
  }

  // Open at a Bekker citation from the URL hash: the exact Greek line if it's
  // present and visible, otherwise the owning column. Instant (no animation) so
  // it doesn't stream scroll-events, and suppressed so it doesn't self-arm.
  // Keyboard focus moving to text the slide has carried off screen or under its column's clip (arrowing through the
  // Greek, tabbing to a footnote): bring it into view, once the browser's own scroll to it has run.
  function revealFocus(e: FocusEvent) {
    const el = e.target instanceof HTMLElement ? e.target : null;
    const follower = el?.closest<HTMLElement>('.lc-follower');
    if (!el || !follower) return;
    requestAnimationFrame(() => {
      if (!el.isConnected || document.activeElement !== el) return;
      const r = el.getBoundingClientRect();
      const area = { viewport: levelViewportHeight(), inset: levelInset() };
      const row = leveledRows.find(row => row.follower === follower);
      if (row && !focusIsVisible(row, r, area)) {
        const s = scrollToPlace(leveledRows, el, area);
        if (s === null) centreOn(el);
        else window.scrollTo({ top: s, behavior: 'instant' });
      }
    });
  }

  // Centre a line on screen. One in a shorter, sliding column moves at its own rate as the page scrolls: aim at
  // the scroll that puts it there.
  function centreOn(el: HTMLElement) {
    const area = { viewport: levelViewportHeight(), inset: levelInset() };
    const s = scrollToPlace(leveledRows, el, area);
    if (s === null) {
      const rect = el.getBoundingClientRect();
      window.scrollTo({ top: window.scrollY + rect.top - centreTarget(rect.height, area), behavior: 'auto' });
    } else window.scrollTo({ top: s, behavior: 'instant' });
  }

  // A line that ends one chapter and begins the next is drawn in two halves
  // (linesFor); a citation of it opens at the chapter that begins there. A
  // search link goes to the line its hit is on, not to the chapter.
  const citedLine = (id: string) =>
    (chapterSection || hlGrkFolds.length || hlEngUnits.length || hitCol ? null : document.getElementById(`${id}-c`)) ?? document.getElementById(id);

  function scrollToCitation(column: string, line: number, sub?: string, again?: number) {
    suppressArmUntil = Date.now() + 800;
    const lineEl = citedLine(lineAnchor(column, line, sub, again));
    if (chapterSection) {
      // English only: the Greek line is hidden, so open at the English section tick.
      const target = view === 'english'
        ? [...document.querySelectorAll(`#col-${column} .english-col .bk-num`)]
            .find((el) => el.textContent?.trim() === String(line))
        : lineEl;
      const el = target ?? document.getElementById(`col-${column}`);
      if (el) alignSection(el);
      return;
    }
    // English view, rows joined: the English tick for that line, if it has one.
    // A line in two halves can have it in both chapters: the last is the one that begins.
    const tickAt = (n: number) => [...document.querySelectorAll<HTMLElement>(`.bk-num[data-cite="${column}${n}"]`)].at(lineEl?.id.endsWith('-c') ? -1 : 0) ?? null;
    // A line the primary prints elsewhere is not down its column: go to its run's own number (1456a7 to 1456a10).
    const run = sub || (trans === 'compare' ? compareLeft : trans) !== engSlot?.id ? null : runTick(segments, column, line);
    const tickEl = sub ? null : tickAt(line) ?? (run === null ? null : tickAt(run));
    if (lineEl && (lineEl as HTMLElement).offsetParent !== null) {
      centreOn(lineEl as HTMLElement);
    } else if (tickEl && tickEl.offsetParent !== null) {
      tickEl.scrollIntoView({ behavior: 'auto', block: 'center' });
    } else {
      document.getElementById(`col-${column}`)?.scrollIntoView({ behavior: 'auto', block: 'start' });
    }
  }

  let _onToggleSettings: () => void;
  let _onCloseSettings: () => void;

  onDestroy(() => {
    unHead?.();
    clearTimeout(hoverTimer);
    if (edgeFrame) cancelAnimationFrame(edgeFrame);
    stopGlide();
    clearTimeout(resizeTimer);
    slide.release(true);
    spyObserver?.disconnect();
    levelRequest++;
    clearTimeout(levelResizeTimer);
    clearLevel(leveledRows);
    levelSheet?.remove();
    if (typeof window !== 'undefined') {
      window.removeEventListener('scroll', onScrollArm);
      window.removeEventListener('scroll', onCtxScroll);
      window.removeEventListener('resize', onResize);
      window.removeEventListener('resize', onLevelResize);
      levelObserver?.disconnect();
      motionQuery?.removeEventListener?.('change', onMotionChange);
      contentObserver?.disconnect();
      clearTimeout(contentTimer);
      window.removeEventListener('scroll', onLevelScroll);
      for (const type of takeoverEvents) window.removeEventListener(type, dropCitedJump);
      readerBody?.removeEventListener('focusin', revealFocus);
      if (levelFrame) cancelAnimationFrame(levelFrame);
      if (pinFrame) cancelAnimationFrame(pinFrame);
      reflowPoint = null;
      if (_onToggleSettings) window.removeEventListener('toggle-settings', _onToggleSettings);
      if (_onCloseSettings)  window.removeEventListener('close-settings',  _onCloseSettings);
      document.removeEventListener('mouseup', checkCopyBtn);
      document.removeEventListener('selectionchange', onSelectionChange);
    }
  });

  function isHit(tok: Token, hits: Set<Token> | null, folds: string[]): boolean {
    if (hits) return hits.has(tok);
    if (!folds.length) return false;
    const f = greekFold(tok.t);
    return f.length > 0 && folds.some(q => f.startsWith(q));
  }
  function esc(s: string): string {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function highlightEng(text: string, marks: EngMarks): string {
    // Sidenote [[sN]] and figure [[figN]] markers are rendered elsewhere (the
    // right rail / an inline figure), so strip them from the prose flow.
    text = text.replace(/\s*\[\[(?:s|fig)\d+\]\]\s*/g, ' ');
    const html = italicTags(markEnglishHtml(text, marks.units, marks.phrase, marks.forms));
    return b ? curlyEnglishHtml(html) : html;
  }
  // §Phase-3 B5: the printed number is stored as `display`; identity is the
  // (scope, number) pair encoded in the label — continuous scope's label IS
  // the display digits (label === display, zero-change case), while a scoped
  // label ("2.3.1") or a star/dagger glyph carries its display as the
  // trailing component. Pure function of the label alone, so both Reader
  // (button text) and FootnotePopup (popup header) can compute it locally
  // without threading an extra value through the marker string itself.
  function fnDisplay(label: string): string {
    if (label === '*' || label === '†') return label;
    const i = label.lastIndexOf('.');
    return i === -1 ? label : label.slice(i + 1);
  }
  // A footnote-bearing translation (Ostwald's third slot, the Isagoge's Owen,
  // or — Phase 4B — an imported overlay; see fnTransIds above) carries inline
  // `[^label]` footnote references; turn each into a clickable superscript.
  // §B4.2: the label is the full scope-qualified identity (continuous scope:
  // plain digits, unchanged from before); the button only ever displays the
  // printed number. `data-fn-trans` records which translation's footnote map
  // to resolve against (§B4.3/4.4) — needed once more than one translation on
  // the page can carry footnotes. A delegated click handler on the column
  // reads both data attributes and opens the footnote popup.
  function renderThird(text: string, transId: string, marks: EngMarks): string {
    // The marker <button> is an atomic inline box, and engines may take a
    // line-break opportunity at its edge even with no space — WKWebView
    // orphans the superscript onto the next line ("pair, | ¹ one thing").
    // Glue it to the word it annotates with a nowrap wrapper. The capture
    // deliberately stops at whitespace, tag brackets, and entities so it can
    // never swallow a fragment of highlightEng's own markup; if a tag abuts
    // the marker the wrapper just holds the marker alone (no worse than
    // before).
    // The lead never takes a "[" that opens a marker, so a word with two notes
    // ("a[^A]b[^B]") cannot swallow the first marker into the second's lead;
    // any other bracket belongs to the word, so "[sic][^1]" glues "[sic]"
    // (and "[^a-z][^1]" glues "[^a-z]": only a whole marker stops the lead).
    // Markers in a row ("one[^1][^2]") share one wrapper, so the second is
    // glued to the first. The prose is escaped by now, so the lead takes an
    // entity ("&amp;") whole. It starts only at a word boundary (text start,
    // whitespace, a tag's end, or just after a marker): it can never begin
    // halfway through an entity, and one scan covers each run of text, where
    // retrying from every start was quadratic on a long run.
    return highlightEng(text, marks).replace(
      /(?<=^|[\s>]|\[\^[\w.*†]+\])((?:[^\s<>&[]|&#?\w+;|\[(?!\^[\w.*†]+\]))*)((?:\[\^[\w.*†]+\])+)/g,
      (_m, lead: string, run: string) => {
        const buttons = [...run.matchAll(/\[\^([\w.*†]+)\]/g)].map(([, label]) => {
          const display = fnDisplay(label);
          return `<button type="button" class="fn-marker" data-fn="${label}" data-fn-trans="${transId}" aria-label="Footnote ${display}">${display}</button>`;
        });
        return `<span class="fn-anchor">${lead}${buttons.join('')}</span>`;
      },
    ).replace(
      // Ostwald italicizes a transliterated Greek word or a title (*ethos,*
      // *Metaphysics*), and the Markdown transcription keeps that as emphasis —
      // the same convention the pipeline already renders as <em> in the
      // footnote text (stage1_ostwald._render_footnote), so the two layers
      // agree. Runs AFTER the footnote pass: a footnote label may itself be a
      // star ([^*]), and a pair of those would otherwise read as one long
      // emphasis. The capture stops at tag brackets and entities, so it can
      // neither span a marker's markup nor unbalance highlightEng's own; a span
      // split across a Bekker gutter boundary (each flow part renders on its
      // own) just stays literal rather than emitting an unclosed tag. A whole
      // tag is matched first and passed through, so the stars INSIDE a
      // marker's tag (data-fn="*" … aria-label="Footnote *") never pair up.
      /(<[^>]*>)|\*(?!\s)([^*<>&]+?)\*/g,
      (_m, tag: string | undefined, inner: string) => tag ?? `<em>${inner}</em>`,
    );
  }

  // A segment renders as one or more blocks split at chapter boundaries.
  // `chapter` is non-null on the block that begins a new chapter (heading shown).
  // Every English slot (primary / Ross / third) lays out as flowing prose with
  // its Bekker numbers floated into the margin at their exact offsets (see
  // flowParts). A GreekLine may be a partial slice of a real line (cont = its
  // tail half, after a mid-line chapter split): it suppresses the repeated id.
  type RLine = GreekLine & { cont?: boolean };
  interface Block { sources?: { seg: Segment; block: Block; bi: number; paragraph: boolean }[]; chapter: string | null; bekker: string; lines: RLine[]; flow: FlowPart[]; oflows: Record<string, FlowPart[]>; otables: Record<string, { n: number; rows: string[][]; column?: string }[]>; sidenotes: number[]; figs: number[]; anchorless?: Record<string, string[]>; }
  // EnrichedBlock annotates each block with the chapter it belongs to (tracking
  // across segments so continuation blocks know their chapter too).
  interface EnrichedBlock extends Block { currentChapter: string; }
  // A flowing-prose part: either a text run (n null) or a Bekker margin marker
  // (text null) placed at an exact mid-sentence offset — no row break.
  interface FlowPart { text: string | null; n: number | null; real: boolean; para?: boolean; column?: string; sourceColumn?: string; anchor?: string; open?: string; openRef?: string; home?: string; }

  // The char position where token `w` begins in a line's text (0 at the start,
  // text.length at/after the end), so a cut preserves the verbatim
  // punctuation/sigla between words on the correct side.
  // locateToken (not a plain indexOf) so a word printed with an editorial
  // siglum inside it ("ἀνακε<κλ>ίσθαι") cuts at its real start; missing it
  // would put the head of the word on both sides of the cut.
  function tokenPos(line: GreekLine, w: number): number {
    if (w <= 0) return 0;
    if (w >= line.tokens.length) return line.text.length;
    let ptr = 0;
    for (let i = 0; i < w; i++) {
      const at = locateToken(line.text, line.tokens[i].t, ptr);
      if (at) ptr = at.end;
    }
    const cut = locateToken(line.text, line.tokens[w].t, ptr);
    return cut ? cut.start : ptr;
  }

  // The sub-line covering tokens [fromW, toW) — used to split a Greek line at a
  // chapter boundary that falls mid-line (most chapters start mid-line). A
  // partial tail (fromW>0) is marked `cont` so the line number/id isn't repeated.
  function lineSlice(line: GreekLine, fromW: number, toW: number): RLine {
    fromW = Math.max(0, fromW);
    toW = Math.min(line.tokens.length, toW);
    if (fromW === 0 && toW === line.tokens.length) return line;
    let text = line.text.slice(tokenPos(line, fromW), tokenPos(line, toW));
    if (fromW > 0) text = text.replace(/^\s+/, '');
    if (toW < line.tokens.length) text = text.replace(/\s+$/, '');
    return { n: line.n, ...(line.again ? { again: line.again } : {}), text, tokens: line.tokens.slice(fromW, toW), cont: fromW > 0 };
  }

  // A cut (Bekker tick, paragraph break, chapter start) must never land inside
  // a footnote [^label] or sidenote/figure [[sN]] marker: each half would miss
  // the patterns that render or strip it and print as prose. A cut inside a
  // run of glued markers ("[^1][^2]", taken as one unit, so cuts never cross)
  // moves to the run's END, because a marker annotates the word BEFORE it:
  // moving to the start would part a footnote from its word and from
  // renderThird's nowrap wrapper.
  const MARKER_RUN = /(?:\[\^[0-9A-Za-z_.*†]+\]|\[\[(?:s|fig)[0-9]+\]\])+/g;
  function snapPastMarker(text: string, off: number): number {
    for (const m of text.matchAll(MARKER_RUN)) {
      if (m.index >= off) break;
      const end = m.index + m[0].length;
      if (off < end) return end;
    }
    return off;
  }

  // Flowing prose with Bekker numbers floated into the margin at their EXACT
  // offsets (no row break, no in-text number, no sentence-boundary snapping).
  // Used for precisely-placed translations like the gloss-aligned Ross.
  function flowParts(text: string, ticks: { n: number; real: boolean; off: number; home?: string }[], paraOffsets: number[] = []): FlowPart[] {
    const ts = [
      ...ticks.map(t => ({ ...t, para: false })),
      ...paraOffsets.map(off => ({ n: 0, real: false, off, para: true, home: undefined })),
    ].sort((a, b) => a.off - b.off || Number(a.para) - Number(b.para));
    const parts: FlowPart[] = [];
    let cur = 0;
    const addText = (s: string) => {
      const segs = s.split('\n');
      for (let i = 0; i < segs.length; i++) {
        if (i > 0) parts.push({ text: '\n', n: null, real: false });
        if (segs[i]) parts.push({ text: segs[i], n: null, real: false });
      }
    };
    for (const t of ts) {
      const off = snapPastMarker(text, Math.max(0, Math.min(t.off, text.length)));
      if (off > cur) { addText(text.slice(cur, off)); cur = off; }
      if (t.para) {
        parts.push({ text: null, n: null, real: false, para: true });
      } else {
        parts.push({ text: null, n: t.n, real: t.real, ...(t.home ? { home: t.home } : {}) });
      }
    }
    if (cur < text.length) addText(text.slice(cur));
    return parts;
  }

  // A standalone tick span is absolutely positioned with no `top`, so its
  // static position decides which line it reads against — and a marker box
  // sitting BETWEEN two text runs attaches to the END of the previous
  // rendered line whenever the marked word starts a new one. The tick then
  // shows a full rendered line (visually a sentence) too early, at every
  // column width. Merging each tick into the FOLLOWING text run as its first
  // child pins its static position to the first line box of the text it
  // marks. (It also keeps `.para-br + .bk-seg` adjacency intact when a tick
  // lands exactly on a paragraph start.) Ticks with an attached table — or
  // with no following text run — keep the standalone rendering.
  type Tick = { n: number | null; real: boolean; column?: string; sourceColumn?: string; anchor?: string; open?: string; openRef?: string };
  type RenderPart = FlowPart & { tick?: Tick };
  function attachTicks(parts: FlowPart[], tableNs: Set<string> = new Set()): RenderPart[] {
    const isText = (p: FlowPart | undefined): p is FlowPart => !!p && p.text !== null && p.text !== '\n';
    const isBreak = (p: FlowPart | undefined): boolean => !!p && (p.text === '\n' || p.para === true);
    const out: RenderPart[] = [];
    for (let i = 0; i < parts.length; i += 1) {
      const part = parts[i];
      const isTick = part.text === null && part.n !== null && !part.para;
      if (isTick && part.n !== null && !tableNs.has(`${part.sourceColumn ?? ''}:${part.n}`)) {
        const next = parts[i + 1];
        if (isText(next)) {
          out.push({ ...next, tick: { n: part.n, real: part.real, column: part.column, sourceColumn: part.sourceColumn, anchor: part.anchor, open: part.open, openRef: part.openRef } });
          i += 1;
          continue;
        }
        // A tick coinciding with a paragraph boundary marks the paragraph's
        // OPENING word: emit the break first, then the opener carrying the
        // tick (leaving the tick standalone before the <br> re-creates the
        // previous-line attachment this helper exists to prevent).
        if (isBreak(next) && isText(parts[i + 2])) {
          out.push(next);
          out.push({ ...parts[i + 2], tick: { n: part.n, real: part.real, column: part.column, sourceColumn: part.sourceColumn, anchor: part.anchor, open: part.open, openRef: part.openRef } });
          i += 2;
          continue;
        }
      }
      out.push(part);
    }
    return out;
  }

  // Group a block's Greek lines into render items: runs of table rows (lines
  // carrying `cells`, e.g. the De Int 22a modal square) become one table; other
  // lines render individually.
  type GreekItem = { table: false; line: RLine } | { table: true; rows: RLine[] };
  function greekItems(lines: RLine[]): GreekItem[] {
    const items: GreekItem[] = [];
    let run: RLine[] = [];
    for (const l of lines) {
      if (l.cells && l.cells.length) { run.push(l); continue; }
      if (run.length) { items.push({ table: true, rows: run }); run = []; }
      items.push({ table: false, line: l });
    }
    if (run.length) items.push({ table: true, rows: run });
    return items;
  }

  function splitSegment(seg: Segment): Block[] {
    const greek = seg.greek;
    const text = seg.english?.text ?? '';
    const allTicks = seg.english?.bekker ?? [];
    const allParas = (seg.english?.markers ?? [])
      .filter(m => m.kind === 'paragraph')
      .map(m => m.offset);
    // The primary English slice [a, b) as flowing prose: its Bekker ticks
    // (rebased into the slice) are floated into the margin at their EXACT char
    // offsets — no sentence-snapping, no row break — so a mid-sentence Bekker
    // number renders where it actually falls instead of jumping to the next
    // sentence start (which the older snapped-row gutter did). The secondary
    // Ross slot uses the same flow model.
    // Ticks and paragraph breaks snap against the whole text before they are
    // assigned to a slice, so one inside a marker that ends a slice goes with
    // the next slice, as its marker-free offset would. A tick snapped to the
    // very end of the text has no next slice, so the last slice with text in
    // it keeps it (not the empty one of a chapter that starts at the end).
    const flowFor = (a: number, b: number): FlowPart[] => {
      const slice = text.slice(a, b);
      const ticks = allTicks
        .map(t => ({ n: t.n, real: t.real, off: snapPastMarker(text, t.offset), home: t.column }))
        .filter(t => t.off >= a && (t.off < b || (b === text.length && a < b)))
        .map(t => ({ ...t, off: t.off - a }))
        .sort((x, y) => x.off - y.off);
      const paras = allParas
        .map(off => snapPastMarker(text, off))
        .filter(off => off > a && off < b)
        .map(off => off - a);
      return markItalics(flowParts(slice, ticks, paras), a, seg.english?.italics);
    };
    // Sidenote numbers ([[sN]] markers) falling in the primary English slice
    // [a, b) — the reader floats these into the right rail (busse works).
    const sidesIn = (a: number, b: number): number[] =>
      [...text.slice(a, b).matchAll(/\[\[s(\d+)\]\]/g)].map(m => Number(m[1]));
    // Diagram numbers ([[figN]] markers) in the slice — rendered inline as figures.
    const figsIn = (a: number, b: number): number[] =>
      [...text.slice(a, b).matchAll(/\[\[fig(\d+)\]\]/g)].map(m => Number(m[1]));
    // Overlay slices for each secondary translation, paired to blocks: the
    // continuation slice (a chapter begun in an earlier column) and one per
    // chapter that starts here. Each lays out as flowing prose with its Bekker
    // numbers floated into the margin at exact offsets. Keyed by translation id
    // so any number of overlays render (the 'third'/footnote-bearing one also
    // carries diagram tables).
    const secPieces = secondaries.map((t) => ({ t, pieces: piecesFor(seg, t) }));
    const flowOf = (p: OverlayPiece | undefined): FlowPart[] =>
      (!p || !p.text) ? [] : flowParts(p.text, (p.bekker ?? []).map(t => ({ n: t.n, real: t.real, off: t.offset })));
    // Without a continuation, a column whose first piece opens a chapter has none of the chapter before:
    // the translator broke at the column where the Greek runs a few words over (EN 1144b, 1158a).
    const pieceCont = (pieces: OverlayPiece[]) => pieces.find(p => p.cont)
      ?? pieces.find(p => !seg.chapterStarts?.some(c => c.chapter === p.chapter));
    const pieceFor = (pieces: OverlayPiece[], chapter: string | null) =>
      pieces.find(p => !p.cont && p.chapter === chapter);
    // {transId: flow} + {transId: tables} for a block, picking each overlay's
    // continuation slice or the slice for `chapter` (null → continuation).
    const overlaysFor = (chapter: string | null): { oflows: Record<string, FlowPart[]>; otables: Record<string, { n: number; rows: string[][]; column?: string }[]> } => {
      const oflows: Record<string, FlowPart[]> = {};
      const otables: Record<string, { n: number; rows: string[][]; column?: string }[]> = {};
      for (const { t, pieces } of secPieces) {
        const p = chapter === null ? pieceCont(pieces) : pieceFor(pieces, chapter);
        oflows[t.id] = flowOf(p);
        if (p?.tables?.length) otables[t.id] = p.tables;
      }
      return { oflows, otables };
    };

    const starts = (seg.chapterStarts ?? []).slice()
      .sort((a, b) => a.beforeLine - b.beforeLine || (a.wordIndex || 0) - (b.wordIndex || 0));
    if (!starts.length) return [{ chapter: null, bekker: '', lines: greek, flow: flowFor(0, text.length), sidenotes: sidesIn(0, text.length), figs: figsIn(0, text.length), ...overlaysFor(null) }];

    // Each chapter boundary is a cut at (line index, word index within the line),
    // and in the English at an offset kept clear of any marker.
    const bounds = starts.map(s => ({
      chapter: s.chapter, bekker: s.bekker, engOffset: snapPastMarker(text, s.engOffset),
      idx: lineIndex(greek, s.beforeLine), word: s.wordIndex || 0,
    }));

    // The Greek lines spanning a block from cut (idxA,wA) to cut (idxB,wB),
    // splitting the boundary lines mid-line where wA/wB > 0.
    const linesFor = (idxA: number, wA: number, idxB: number, wB: number): RLine[] => {
      if (idxA >= greek.length) return [];
      if (idxA === idxB) {                       // block lies within one line
        const sl = lineSlice(greek[idxA], wA, wB);
        return sl.tokens.length || sl.text.trim() ? [sl] : [];
      }
      const res: RLine[] = [];
      for (let i = idxA; i < idxB && i < greek.length; i++) {
        res.push(i === idxA && wA > 0 ? lineSlice(greek[i], wA, greek[i].tokens.length) : greek[i]);
      }
      if (wB > 0 && idxB < greek.length) res.push(lineSlice(greek[idxB], 0, wB));
      return res;
    };

    const blocks: Block[] = [];
    const first = bounds[0];
    // Lines/English before the first chapter start continue the previous chapter.
    if (first.idx > 0 || first.word > 0 || first.engOffset > 0) {
      blocks.push({
        chapter: null, bekker: '',
        lines: linesFor(0, 0, first.idx, first.word),
        flow: flowFor(0, first.engOffset), sidenotes: sidesIn(0, first.engOffset), figs: figsIn(0, first.engOffset), ...overlaysFor(null),
      });
    }
    for (let i = 0; i < bounds.length; i++) {
      const b = bounds[i];
      const next = bounds[i + 1];
      const engTo = next ? next.engOffset : text.length;
      blocks.push({
        chapter: b.chapter, bekker: b.bekker,
        lines: linesFor(b.idx, b.word, next ? next.idx : greek.length, next ? next.word : 0),
        flow: flowFor(b.engOffset, engTo), sidenotes: sidesIn(b.engOffset, engTo), figs: figsIn(b.engOffset, engTo), ...overlaysFor(b.chapter),
      });
    }
    return blocks;
  }

  // Active popup state
  let popup: { token: Token; anchor: { x: number; y: number } } | null = null;
  // Active footnote popup (footnote-bearing translations' `[^label]`
  // markers). Opens on hover, with a short close-delay so the cursor can
  // travel from the marker into the popup without it vanishing; click/Enter
  // also open it (touch + keyboard). §B4.3: carries `transId` (from the
  // marker's `data-fn-trans`) alongside the label, so FootnotePopup knows
  // WHICH translation's footnote map to resolve `n` against.
  let footnote: { n: string; transId: string; anchor: { x: number; y: number } } | null = null;
  // A click PINS the popup open (it stays until you dismiss it); hover opens it
  // transiently with a short close delay. Pinning makes click-to-read reliable.
  let fnPinned = false;
  let fnCloseTimer: ReturnType<typeof setTimeout> | null = null;
  function cancelFnClose() {
    if (fnCloseTimer) { clearTimeout(fnCloseTimer); fnCloseTimer = null; }
  }
  function scheduleFnClose() {
    if (fnPinned) return;            // a clicked (pinned) note ignores hover-out
    cancelFnClose();
    fnCloseTimer = setTimeout(() => { footnote = null; fnCloseTimer = null; }, 180);
  }
  // Commentary-class notes (imports whose sentinel declared render=endnote)
  // open the slide-in sidebar, click-only — a hover-triggered sidebar would
  // yank the whole layout on every marker fly-over. The hook is the same
  // lazy window global pattern FootnotePopup uses; on the site build it is
  // never installed, so this always returns null there.
  let endnote: { n: string; transId: string } | null = null;
  function noteRenderFor(transId: string): 'endnote' | null {
    if (!transId) return null;
    const hook = (globalThis as {
      __ARISTOTLE_IMPORT_NOTE_RENDER__?: (work: string, id: string) => 'endnote' | null;
    }).__ARISTOTLE_IMPORT_NOTE_RENDER__;
    return hook ? hook(work, transId) : null;
  }
  function closeEndnote() { endnote = null; }

  function showFootnote(marker: Element, pin = false) {
    cancelFnClose();
    const n = marker.getAttribute('data-fn') ?? '';
    const transId = marker.getAttribute('data-fn-trans') ?? '';
    if (noteRenderFor(transId) === 'endnote') {
      // The sidebar and the popover are mutually exclusive presentations.
      if (pin) { endnote = { n, transId }; closeFootnote(); }
      return;
    }
    if (pin) { fnPinned = true; closeEndnote(); }
    if (footnote?.n === n && footnote?.transId === transId) return;
    const r = marker.getBoundingClientRect();
    footnote = { n, transId, anchor: { x: r.left, y: r.bottom } };
  }
  function onFootnoteOver(e: MouseEvent) {
    const marker = (e.target as HTMLElement | null)?.closest?.('.fn-marker');
    if (marker) showFootnote(marker);
  }
  function onFootnoteOut(e: MouseEvent) {
    if ((e.target as HTMLElement | null)?.closest?.('.fn-marker')) scheduleFnClose();
  }
  // Closing a note hands focus back to its mark; that focus must not reopen it.
  let fnRefocus = false;
  function onFootnoteFocus(e: FocusEvent) {
    if (fnRefocus) return;
    const marker = (e.target as HTMLElement | null)?.closest?.('.fn-marker');
    if (marker) showFootnote(marker);
  }
  function onFootnoteBlur(e: FocusEvent) {
    if ((e.target as HTMLElement | null)?.closest?.('.fn-marker')) scheduleFnClose();
  }
  function onFootnoteClick(e: MouseEvent | KeyboardEvent) {
    const marker = (e.target as HTMLElement | null)?.closest?.('.fn-marker');
    if (!marker) return;
    if (e instanceof KeyboardEvent && e.key !== 'Enter' && e.key !== ' ') return;
    e.preventDefault();
    e.stopPropagation();
    showFootnote(marker, true);
  }
  function closeFootnote() {
    cancelFnClose(); fnPinned = false; footnote = null;
    fnRefocus = true; setTimeout(() => { fnRefocus = false; }, 0);
  }
  // Click anywhere outside the marker/popup dismisses a pinned note; same
  // for the Bekker-numbers info popover.
  function onDocPointerDown(e: MouseEvent) {
    const t = e.target as HTMLElement | null;
    pressed = held ? { x: e.clientX, y: e.clientY } : null;
    if (bekkerInfoOpen && !t?.closest?.('.bekker-info')) bekkerInfoOpen = false;
    if (endnote && !t?.closest?.('.fn-marker') && !t?.closest?.('.endnote-sidebar')) closeEndnote();
    if (!fnPinned) return;
    if (t?.closest?.('.fn-marker') || t?.closest?.('.footnote-popup')) return;
    closeFootnote();
  }

  onMount(async () => {
    scrollTimelineSupported = globalThis.CSS?.supports?.('animation-timeline: scroll()') ?? false;
    // Remember which book of this work was last open, for the work switcher —
    // and stamp the work's recency so hosts can offer "continue reading".
    try { localStorage.setItem(`reader-book-${work}`, String(bookNum)); } catch {}
    touchRecent(work);

    // Restore font-size / line-height prefs.
    const savedFs = (() => { try { return localStorage.getItem(FS_KEY); } catch { return null; } })();
    if (savedFs) { const v = parseFloat(savedFs); if (!isNaN(v)) fsScale = v; }
    const savedLh = (() => { try { return localStorage.getItem(LH_KEY); } catch { return null; } })();
    if (savedLh) { const v = parseFloat(savedLh); if (!isNaN(v)) lhScale = v; }
    const savedColw = (() => { try { return localStorage.getItem(COLW_KEY); } catch { return null; } })();
    if (savedColw) { const v = parseFloat(savedColw); if (!isNaN(v)) colScale = v; }
    const savedCite = (() => { try { return localStorage.getItem(CITE_KEY); } catch { return null; } })();
    // Storage that cannot be read would show the notice on every visit: then it stays hidden.
    levelNoticeSeen = Date.now() >= LEVEL_NOTICE_END
      || (() => { try { return localStorage.getItem(LEVEL_NOTICE_KEY) === '1'; } catch { return true; } })();
    try { linksEnabled = localStorage.getItem(LINKS_KEY) === '1'; } catch {}
    linksNoticeSeen = linksEnabled || (() => { try { return localStorage.getItem(LINKS_NOTICE_KEY) === '1'; } catch { return true; } })();
    if (savedCite !== null) citeCopy = savedCite === 'true';
    try { const saved = localStorage.getItem(LEVEL_KEY); levelEnabled = saved === null ? levelDefault() : saved !== '0'; } catch { levelEnabled = levelDefault(); }
    try { motionQuery = matchMedia('(prefers-reduced-motion: reduce)'); motionQuery.addEventListener?.('change', onMotionChange); } catch {}
    if (b) {
      // Mobile emulation can settle after the script's first width read.
      vw = window.innerWidth;
      const savedGf = (() => { try { return localStorage.getItem(GFONT_KEY); } catch { return null; } })();
      const savedEf = (() => { try { return localStorage.getItem(EFONT_KEY); } catch { return null; } })();
      const fonts = restoreReaderFonts(savedGf, savedEf);
      setGFont(fonts.gfont);
      setEFont(fonts.efont);
      wpOver = (() => { try { return localStorage.getItem(WP_KEY) === 'over'; } catch { return false; } })();
      fullGreek = (() => { try { return localStorage.getItem('reader-full-greek') === '1'; } catch { return false; } })();
      runningGreek = (() => { try { return localStorage.getItem('reader-running-greek') === '1'; } catch { return false; } })();
      bHead();
    }

    // Settings sidebar events (dispatched by ReaderShell.astro and Escape handler).
    _onToggleSettings = () => { settingsOpen ? closeSettings() : openSettings(); };
    _onCloseSettings  = () => { if (settingsOpen) closeSettings(); };
    window.addEventListener('toggle-settings', _onToggleSettings);
    window.addEventListener('close-settings',  _onCloseSettings);
    const params = new URLSearchParams(window.location.search);
    hlGrkFolds = (params.get('hlg') ?? '').trim().split(/\s+/).filter(Boolean)
      .map(t => greekFold(t.replace(/\*/g, ''))).filter(Boolean);
    hlEngUnits = englishQueryUnits(params.get('hle') ?? '');
    hlEngPhrase = params.get('hlm') === 'phrase';
    hlEngForms = params.get('hlf') === 'any';
    const hlt = params.get('hlt');
    if (hlt) {
      const at = hlt.lastIndexOf(':');
      hitCol = hlt.slice(0, at);
      hitPos = hlt.slice(at + 1).split(',').map(Number).filter(Number.isInteger);
    }
    const loc = params.get('loc');
    let locCol = '';
    let locLine = NaN;
    if (loc) {
      const [col, ln] = loc.split(':');
      locCol = col;
      // A lettered line arrives as "5a": the id keeps the letter, and the
      // nearest-line fallback below reads the number in front of it.
      locLine = parseInt(ln, 10);
      targetId = `L${col}-${ln}`;
    }
    // Restore saved view, but a jump-in (loc/highlight) forces bilingual so the
    // target Greek line is on screen.
    if (loc || hlGrkFolds.length || hitCol) {
      view = 'both';
    } else {
      const saved = (() => { try { return localStorage.getItem('reader-view'); } catch { return null; } })();
      if (saved === 'greek' || saved === 'english' || saved === 'both') view = saved;
      // No saved choice: a phone defaults to English only (the bilingual columns
      // are cramped on a narrow screen); desktop stays bilingual. The toggle —
      // and any saved choice — overrides this on either. B stacks each passage
      // on a phone at full reading size, so Both stays its default there.
      else if (!b && window.matchMedia('(max-width: 680px)').matches) view = 'english';
    }
    const validTrans = new Set([...translations.map(t => t.id), ...(canCompare ? ['compare'] : [])]);
    const savedTrans = (() => { try { return localStorage.getItem(TRANS_KEY); } catch { return null; } })();
    if (savedTrans && validTrans.has(savedTrans)) trans = savedTrans;
    // A restored single choice is also the one "leave compare" returns to.
    if (trans !== 'compare') lastSingle = trans;
    // Restore the chosen compare pair (set in the settings sidebar).
    const transIds = new Set(translations.map(t => t.id));
    const savedL = (() => { try { return localStorage.getItem(CMPL_KEY); } catch { return null; } })();
    const savedR = (() => { try { return localStorage.getItem(CMPR_KEY); } catch { return null; } })();
    if (savedL && transIds.has(savedL)) compareLeft = savedL;
    if (savedR && transIds.has(savedR)) compareRight = savedR;
    // The old settings could save one translation on both sides, and a saved one can be gone: never the same twice.
    if (compareRight === compareLeft) compareRight = translations.find(t => t.id !== compareLeft)?.id ?? compareRight;
    // The home index links can preselect a view/translation via query params.
    const qView = params.get('view');
    if (qView === 'greek' || qView === 'both' || qView === 'english') view = qView;
    const qTrans = params.get('trans');
    if (qTrans && validTrans.has(qTrans)) { trans = qTrans; if (view === 'greek') view = 'both'; }
    try {
      // Already seeded from the build-time prop in the normal (SSR) path; only
      // fetch when the reader was mounted without it.
      if (!bookData) {
        const data = await fetchBook(work, bookNum);
        segments = data.segments;
      }
    } catch (e) {
      error = String(e);
    } finally {
      loading = false;
      // After Svelte renders, scroll to the jumped-to line (loc), a Bekker
      // citation in the hash, or a plain element-id hash.
      const hash = window.location.hash.slice(1);
      setTimeout(() => {
        if (!readerBody) return;
        // Panels that narrow the reader (the library rail, notes) rewrap the text without resizing the window.
        if (typeof ResizeObserver !== 'undefined') {
          let bodyWidth = 0;
          levelObserver = new ResizeObserver(([entry]) => {
            const width = entry.contentRect.width;
            if (bodyWidth && Math.abs(width - bodyWidth) > 0.5) {
              clearTimeout(levelResizeTimer);
              levelResizeTimer = setTimeout(scheduleEven, 120);
            }
            bodyWidth = width;
          });
          levelObserver.observe(readerBody);
        }
        if (targetId) {
          let el = citedLine(targetId);
          if (el) targetId = el.id;
          // Snap to the nearest existing line in the column if the exact
          // citation line isn't a Greek line break (e.g. mid-line citations).
          if (!el && locCol && !Number.isNaN(locLine)) {
            // nearestLineAnchor sees lettered lines. Matching /-(\d+)$/ here
            // did not: GA 775a prints 11a/11b/11c and no bare 11, so a
            // citation of "775a11" skipped the whole group and snapped back to
            // line 10 — a confidently wrong line, which is worse than none.
            const seg = document.getElementById(`col-${locCol}`);
            const ids = [...(joinColumns ? document.querySelectorAll(`.greek-line[id^="L${locCol}-"]`) : (seg?.querySelectorAll('.greek-line') ?? []))].map((n) => n.id);
            const near = nearestLineAnchor(ids, locCol, locLine);
            const bestEl = near ? document.getElementById(near) : null;
            if (bestEl) { el = bestEl; targetId = near as string; }
          }
          // A chapter-section jump aligns the section (or, Greek hidden, its
          // English tick) to the reading area's top; see scrollToCitation.
          // The section the nearest-line fallback resolved to, not the one cited.
          if (el && chapterSection && locCol && !Number.isNaN(locLine)) scrollToCitation(locCol, Number(/-(\d+)$/.exec(el.id)?.[1] ?? locLine));
          else if (el) {
            suppressArmUntil = Date.now() + 1500;
            el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            holdCitation(el);
          }
        } else if (hash) {
          const ref = parseBekker(hash);
          if (ref) {
            scrollToCitation(ref.column, ref.line, ref.sub, ref.again);
            // The rows level when their anchors arrive, which moves a line in a sliding column: land on it again then.
            const id = lineAnchor(ref.column, ref.line, ref.sub, ref.again);
            const cited = chapterSection ? null : citedLine(id);
            if (cited) holdCitation(cited);
            lastCite = `${ref.column}${lineRef(ref.line, ref.sub, ref.again)}`;
            // Tint the cited line so a shared link makes the passage obvious.
            targetId = cited?.id ?? id;
          } else {
            // Column-level citations (the scroll-spy writes bare "#1107a" when
            // the Greek column is hidden) target the segment element col-<col>.
            // Instant, like scrollToCitation: a smooth animation started during
            // hydration gets canceled by layout churn and strands the reader at
            // the top.
            const el = document.getElementById(hash) ?? document.getElementById(`col-${hash}`);
            if (el) {
              suppressArmUntil = Date.now() + 1500;
              el.scrollIntoView({ behavior: 'auto', block: 'start' });
            }
          }
        }
        // Begin live URL tracking once the reader actually scrolls (programmatic
        // jumps above are suppressed), so an opened #citation isn't overwritten.
        window.addEventListener('scroll', onScrollArm, { passive: true });
        window.addEventListener('scroll', onCtxScroll, { passive: true });
        window.addEventListener('resize', onResize);
        window.addEventListener('resize', onLevelResize);
        window.addEventListener('scroll', onLevelScroll, { passive: true });
        for (const type of takeoverEvents) window.addEventListener(type, dropCitedJump, { passive: true });
        readerBody.addEventListener('focusin', revealFocus);
        document.addEventListener('mouseup', checkCopyBtn);
        document.addEventListener('selectionchange', onSelectionChange);
        updateChapterContext();
        mounted = true;
        if (b) rove(visibleToks()[0] ?? null);
      }, 0);
    }
  });

  // A point in the follower moves at a different rate from the page. Use the
  // change in screen position after each scroll to estimate the next step.
  function restorePlace(pointY: () => number, startY: number) {
    const offset = () => pointY() - startY;
    let distance = offset();
    if (!leveledRows.length) {
      if (Math.abs(distance) > 0.5) window.scrollBy({ top: distance, behavior: 'instant' });
      return;
    }
    let rate = 1;
    for (let i = 0; i < 10 && Math.abs(distance) > 0.5; i++) {
      const step = distance / rate;
      window.scrollBy({ top: step, behavior: 'instant' });
      updateLevel(leveledRows);
      const next = offset();
      if (Math.abs(step) > 0.5 && distance !== next) rate = (distance - next) / step;
      if (distance === next) break;
      distance = next;
    }
  }

  // Capture before changing popup, then compensate as its width change
  // reflows the text. Refresh anchors again at the end of the transition.
  // `reveal`: the word panel may be about to cover the point. It is brought clear in the same movement.
  function pinAcrossReflow(el: HTMLElement | null, reveal = false) {
    if (!el || typeof window === 'undefined') return;
    stopGlide();
    if (pinFrame) cancelAnimationFrame(pinFrame);
    const pointY = () => el.getBoundingClientRect().top;
    const scrolled = window.scrollY;
    reflowPoint = { pointY, startY: pointY() };
    if (scrollTimelineSupported) {
      stopLevelAnimation(leveledRows);
      updateLevel(leveledRows);
    }
    suppressArmUntil = Date.now() + 500;
    const until = Date.now() + 360;
    let asked = !reveal;
    const step = () => {
      if (!reflowPoint) return;
      const { pointY } = reflowPoint;
      const reflowing = Date.now() < until;
      if (!asked) {                         // the panel is drawn by now, and has its height
        asked = true;
        const target = tapTarget(el);
        // From where the word is, if the page was still scrolling under the tap: that scroll is the reader's.
        reflowPoint.startY -= window.scrollY - scrolled;
        if (target) reflowPoint.goal = { from: reflowPoint.startY, to: target.y + pointY() - firstLine(el).top, begun: performance.now() };
      }
      const { goal } = reflowPoint;
      if (goal) reflowPoint.startY = goal.from + (goal.to - goal.from) * (!reflowing || lessMotion() ? 1 : eased((performance.now() - goal.begun) / (GLIDE - 20)));
      const { startY } = reflowPoint;
      if (!reflowing && levelData) setupColumns(true);
      else if (leveledRows.length) updateLevel(leveledRows);
      const delta = pointY() - startY;
      if (Math.abs(delta) >= 0.5) {
        if (goal && leveledRows.length) {
          window.scrollTo({ top: scrollPlacing(placed(el), startY + firstLine(el).top - pointY(), window.scrollY, maxScroll()), behavior: 'instant' });
          updateLevel(leveledRows);
        } else if (leveledRows.length) restorePlace(pointY, startY);
        else window.scrollBy(0, delta);
      }
      pinFrame = reflowing ? requestAnimationFrame(step) : 0;
      if (!reflowing) {
        reflowPoint = null;
        playLevelAnimation();
        if (slide.active && held) bringLevel(true);
        if (reveal && links?.lit) placeEdge();
        if (reveal && popup) showTapped(el);        // nothing, unless the window changed under it (Safari's bar)
      }
    };
    pinFrame = requestAnimationFrame(step);
  }

  // The line currently at the top of the reading area — the fallback anchor to
  // keep fixed when the sidebar closes after the clicked word has scrolled away.
  function topAnchor(): HTMLElement | null {
    const ctrlBottom = b ? readingTop() : document.querySelector('.reader-controls')?.getBoundingClientRect().bottom ?? 0;
    const inset = ctrlBottom + 8;
    const greekVisible = view === 'greek' || view === 'both';
    const els = document.querySelectorAll<HTMLElement>(greekVisible ? '.greek-line[id]' : '.segment[id]');
    let best: HTMLElement | null = null, bestDiff = Infinity;
    for (const el of els) {
      const diff = Math.abs(el.getBoundingClientRect().top - inset);
      if (diff < bestDiff) { bestDiff = diff; best = el; }
    }
    return best;
  }

  // On screen below the controls, and inside its column's clip when that column follows.
  function inViewport(el: HTMLElement): boolean {
    const r = el.getBoundingClientRect();
    const clip = el.closest('.lc-follower')?.getBoundingClientRect();
    const top = Math.max(clip ? levelInset() : readingTop(), clip?.top ?? -Infinity);
    const bottom = Math.min(levelViewportHeight(), clip?.bottom ?? Infinity);
    return r.bottom > top && r.top < bottom;
  }

  // The word whose click opened the sidebar — pinned again on close so the
  // passage lands back exactly where it opened (symmetric), unless the reader
  // scrolled it out of view, in which case we keep the current top line fixed.
  let pinnedTok: HTMLElement | null = null;

  function handleTokenClick(e: MouseEvent, token: Token | null) {
    if (!token) return;
    e.stopPropagation();
    const el = e.currentTarget as HTMLElement;
    if (links && takesFirstTap(el)) { if (b) rove(el); showTapped(el); return; }
    const rect = el.getBoundingClientRect();
    // Only the first open reflows the body (adds .word-open); switching words
    // while the sidebar is already open changes nothing about the layout.
    // B at the top of the page keeps the page top still, as the kit does: the
    // book head stays where it was and the word moves with the reflow.
    const opening = !popup;
    if (sheetScreen()) toReveal = el;
    if (opening) { pinnedTok = el; if (leveledRows.length || !b || window.scrollY > 0 || sheetScreen()) pinAcrossReflow(el); }
    if (b) { popupPlace = wordPlace(el); rove(el); }
    popup = { token, anchor: { x: rect.left, y: rect.bottom } };
    if (links?.lit) tick().then(placeEdge);
    if (!opening && !sheetScreen() && links?.lit) tick().then(() => { if (popup) showTapped(el); });
  }

  function closePopup() {
    if (popup) pinAcrossReflow(pinnedTok && inViewport(pinnedTok) ? pinnedTok : topAnchor());
    const word = b ? document.querySelector<HTMLElement>('.reader-body .tok.active') : null;
    popup = null;
    pinnedTok = null;
    if (links) releaseLight();
    // Escape returns focus to the word the panel was showing (R-A4), after
    // the panel has handed focus back to where it opened.
    if (word) tick().then(() => word.focus({ preventScroll: true }));
  }

  // A chapter's first line always shows its Bekker reference ("a16", "b25"),
  // in the Greek and in every English column, however the line is numbered.
  // A chapter that opens on line 1 keeps its column label. Null for chapters
  // of non-Bekker works and section-numbered ones.
  function chapterOpen(column: string, block: Block): { n: number; ref: string; label: string } | null {
    if (hideLineNums || nonBekker || chapterSection || !block.chapter) return null;
    const l = block.lines[0];
    if (!l || (l.n === 1 && !l.sub)) return null;
    const ref = lineRef(l.n, l.sub);
    return { n: l.n, ref, label: `${column.slice(-1)}${ref}` };
  }
  // The flow with the chapter's opening tick labelled, or added when the
  // English has none at the chapter's first word. A later tick for the same
  // line of the same column is dropped: the column has one line of that
  // number. A joined chapter's next column keeps its own.
  function openFlow(flow: FlowPart[], column: string, block: Block, primary: boolean): FlowPart[] {
    const o = chapterOpen(column, block);
    if (!o) return flow;
    // A translator who opens the chapter a column later (an anchors file's
    // `cut: true` on his first word) has this line's English before the heading.
    if (primary && block.sources?.[0].seg.chapterStarts?.some(c => c.chapter === block.chapter && c.later)) return flow;
    const isTick = (p: FlowPart) => p.text === null && p.n !== null && !p.para;
    const firstText = flow.findIndex(p => p.text !== null && p.text !== '\n');
    const lead = firstText === -1 ? flow.length : firstText;
    const at = flow.findIndex((p, i) => i < lead && isTick(p) && p.n === o.n);
    const mark = { open: o.label, openRef: o.ref, real: true };
    // Moved lines can open the chapter before its first line (Poetics 1452b30
    // before 28): the reference stays with that line's own words.
    if (primary && block.sources?.[0].seg.english?.moved?.some(r => r.before === o.n)) {
      return flow.map(p => isTick(p) && p.n === o.n && (!p.sourceColumn || p.sourceColumn === column) ? { ...p, ...mark } : p);
    }
    if (at !== -1) return flow.map((p, i) => i === at ? { ...p, ...mark } : p);
    const dup = flow.findIndex((p, i) => i >= lead && isTick(p) && p.n === o.n && (!p.sourceColumn || p.sourceColumn === column));
    const rest = flow.filter((_, i) => i !== dup);
    // In a joined flow the tick names the opening column, even when that column has no English here.
    const tick: FlowPart = { text: null, n: o.n, ...mark, ...(flow.some(p => p.sourceColumn) ? { sourceColumn: column } : {}) };
    return [...rest.slice(0, lead), tick, ...rest.slice(lead)];
  }

  // Show line number only for multiples of 5 (and line 1). Suppressed entirely
  // for non-Bekker works whose synthetic line numbers aren't meaningful.
  function showLineNum(n: number, sub?: string): string {
    if (hideLineNums) return '';
    // Every section is numbered, as an edition's margin numbers them.
    if (chapterSection) return lineRef(n, sub);
    // A lettered line always prints its own number: it is the second line
    // called 5 in that column, and an unlabelled one reads as a stray.
    if (sub) return lineRef(n, sub);
    if (n === 1 || n % 5 === 0) return String(n);
    return '';
  }

  // ── Copy-with-citation helpers ────────────────────────────────────────────
  function nearestGreekLine(node: Node): HTMLElement | null {
    let n: Node | null = node;
    while (n && n !== document.body) {
      if (n instanceof HTMLElement && n.classList.contains('greek-line')) return n;
      n = n.parentNode;
    }
    return null;
  }
  function greekCiteForRange(range: Range): string | null {
    const startLine = nearestGreekLine(range.startContainer);
    const endLine   = nearestGreekLine(range.endContainer);
    if (!startLine && !endLine) return null;
    const at = (line: HTMLElement) => { const c = anchorCite(line.id); return c && citeLabelOf(workMeta, c); };
    const s = startLine ? at(startLine) : null;
    const f = endLine   ? at(endLine)   : null;
    const abbr = workMeta?.abbr ?? '';
    return (s && f && s !== f) ? `(${abbr} ${s}–${f})` : `(${abbr} ${s ?? f})`;
  }

  function handleCopy(e: ClipboardEvent) {
    if (!b && !citeCopy) return;
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) return;
    const raw = sel.toString();
    const cite = citeCopy && raw.trim() ? greekCiteForRange(sel.getRangeAt(0)) : null;
    if (cite) {
      e.clipboardData?.setData('text/plain', raw.replace(/\u2060/g, '').trim() + '\n' + cite);
      e.preventDefault();
    } else if (b && raw.includes('\u2060')) {
      // Only the B English's em-dash joiner is taken out; the selection is
      // otherwise copied as the browser would, edge spaces included.
      e.clipboardData?.setData('text/plain', raw.replace(/\u2060/g, ''));
      e.preventDefault();
    }
  }

  // ── Floating copy button (appears on Greek text selection) ────────────────
  let copyBtnPos: { x: number; y: number } | null = null;

  function checkCopyBtn() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) { copyBtnPos = null; return; }
    const range = sel.getRangeAt(0);
    if (!nearestGreekLine(range.startContainer) && !nearestGreekLine(range.endContainer)) {
      copyBtnPos = null; return;
    }
    const rect = range.getBoundingClientRect();
    if (!rect.width && !rect.height) { copyBtnPos = null; return; }
    copyBtnPos = { x: rect.right, y: rect.top };
  }

  function onSelectionChange() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed) copyBtnPos = null;
  }

  function clickCopyBtn() {
    const sel = window.getSelection();
    if (!sel || sel.rangeCount === 0) { copyBtnPos = null; return; }
    const text = sel.toString().replace(/\u2060/g, '').trim();
    const cite = greekCiteForRange(sel.getRangeAt(0));
    const full = cite ? text + '\n' + cite : text;
    navigator.clipboard.writeText(full).catch(() => {});
    copyBtnPos = null;
  }
</script>

<!-- View toggle and Print control are rendered in the reader header on desktop
     and inside the ⚙ Settings sidebar on mobile (CSS scopes which is visible).
     Top-level snippets keep a single source of markup and one printMenuOpen. -->
{#snippet viewToggle()}
  <div class="view-toggle" role="group" aria-label="Reading view">
    <button class:active={view === 'greek'} aria-pressed={view === 'greek'} on:click={() => setView('greek')}>Greek</button>
    <button class:active={view === 'both'} aria-pressed={view === 'both'} on:click={() => setView('both')}>Both</button>
    <button class:active={view === 'english'} aria-pressed={view === 'english'} on:click={() => setView('english')}>English</button>
  </div>
{/snippet}

{#snippet printControl()}
  {#if chaptersInBook.length > 1}
    <div class="print-menu">
      <button class="print-btn" on:click={togglePrintMenu} title="Print or save as PDF" aria-label="Print or save as PDF">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M6 9V2h12v7" />
          <path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2" />
          <rect x="6" y="14" width="12" height="8" />
        </svg>
        <span class="print-btn-label">Print</span>
        <svg class="print-chevron" viewBox="0 0 10 6" width="8" height="5" fill="currentColor" aria-hidden="true"><path d="M0 0l5 6 5-6z"/></svg>
      </button>
      {#if printMenuOpen}
        <div class="print-dropdown">
          <button class="print-dd-item" on:click={() => { printMenuOpen = false; printReader(); }}>Full book</button>
          <div class="print-dd-sep" role="separator"></div>
          {#each chaptersInBook as ch}
            <button class="print-dd-item" on:click={() => { printMenuOpen = false; printSingleChapter(ch); }}>
              {#if bookLabel}{bookLabel}, {/if}Chapter {ch}
            </button>
          {/each}
        </div>
      {/if}
    </div>
  {:else}
    <button class="print-btn" on:click={printReader} title="Print or save as PDF" aria-label="Print or save as PDF">
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M6 9V2h12v7" />
        <path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2" />
        <rect x="6" y="14" width="12" height="8" />
      </svg>
      <span class="print-btn-label">Print</span>
    </button>
  {/if}
{/snippet}

{#if loading}
  <p style="padding:2rem;font-family:system-ui;color:#888">Loading Book {bookNum}…</p>
{:else if error}
  <p style="padding:2rem;color:red">{error}</p>
{:else}
  {#snippet greekToks(parts: LinePart[])}{#each parts as part}{#if part.tok}<!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions --><span
        class="tok"
        class:active={popup?.token === part.tok}
        class:hit={isHit(part.tok, hitSet, hlGrkFolds)}
        role={b ? 'button' : undefined}
        tabindex={b ? -1 : undefined}
        on:click={(e) => handleTokenClick(e, part.tok)}
      >{b ? greekElision(part.text) : part.text}</span>{:else}{b ? greekElision(part.text) : part.text}{/if}{/each}{/snippet}
  {#snippet greekLines(seg: Segment, block: Block, bi: number)}
              {#each greekItems(block.lines) as item, li}
                {#if item.table}
                  <!-- Greek inline table (the TLG ⎪ column square, e.g. De Int 22a). -->
                  <table class="greek-table"><tbody>
                    {#each item.rows as row, ri}
                      <tr id={lineAnchor(seg.column, row.n, row.sub, row.again)} class:target={targetId === lineAnchor(seg.column, row.n, row.sub, row.again)}>
                        <td class="line-num" data-bekker-column={seg.column} data-bekker-line={lineRef(row.n, row.sub)}>{(li === 0 && ri === 0 ? chapterOpen(seg.column, block)?.label : undefined) ?? showLineNum(row.n, row.sub)}</td>
                        {#each (row.cells ?? []) as cell}
                          <td class="line-text" lang="grc">{@render greekToks(cellParts(cell))}</td>
                        {/each}
                      </tr>
                    {/each}
                  </tbody></table>
                {:else}
                  {@const opening = li === 0 ? chapterOpen(seg.column, block) : null}
                  {@const num = opening?.label ?? lineLabel(seg.column, item.line, bi === 0 && li === 0, seg.greek[seg.greek.length - 1])}
                  <!-- No whitespace between the parts below: with Running Greek the
                       lines are inline, and a space between the margin number, the
                       chit and the text would let a line break land between them,
                       leaving the number and chit at the end of the line before. The
                       one space is the {' '} at the END of the line, a real space rather
                       than CSS content so a copied passage keeps its words apart. It
                       belongs to the line it ends: a selection that stops in it cites
                       and paints that line, not the next one.
                       The siglum sits in the margin at the gutter's edge; when the
                       line also carries a Bekker number, it slides left of it —
                       the number never yields its slot. A quotation's `lo` is a
                       bare line number, so it belongs to the unlettered line:
                       without the `sub` guard a quotation starting at 244b5 drew its
                       sigla twice, once on 5 and again on 5a.
                       The chit (Running Greek only) is the line's own citation
                       ("a5") in the text where the line starts. It comes before the
                       number because Chrome sets an empty-width number left alone after
                       a break on the line before; held to the chit's text it cannot.
                       Drawn from data-chit by ::before so copying and the offset
                       walkers never see it. -->
                  <div class="greek-line" id={item.line.cont ? `${lineAnchor(seg.column, item.line.n, item.line.sub, item.line.again)}-c` : lineAnchor(seg.column, item.line.n, item.line.sub, item.line.again)} class:target={targetId === `${lineAnchor(seg.column, item.line.n, item.line.sub, item.line.again)}${item.line.cont ? '-c' : ''}`} class:cont={item.line.cont} class:b-gl={b}
                    >{#if b && runningGreek && num}<span class="b-chit" data-chit={chitLabel(seg.column, item.line)} aria-hidden="true"></span>{/if}<span class="line-num" data-bekker-column={seg.column} data-bekker-line={lineRef(item.line.n, item.line.sub)} class:b-ln={b} class:col={b && !nonBekker && num.startsWith(seg.column)}>{num}</span
                    >{#if !item.line.cont && !item.line.sub && !item.line.again && quoteStarts.has(`${seg.column}:${item.line.n}`)}<span class="quotation-sigla" class:has-num={showLineNum(item.line.n) !== ''}
                      >{#each quoteStarts.get(`${seg.column}:${item.line.n}`) ?? [] as q}<QuotationMarker quotation={q} />{/each}</span
                    >{/if}<span class="line-text" class:b-lt={b} lang="grc">{@render greekToks(lineParts(item.line))}</span
                  >{#if b && runningGreek}{' '}{/if}</div>
                {/if}
              {/each}
  {/snippet}

  {#snippet chapterHead(block: Block)}
    {#if b}
      {@const title = chapterTitleB(block.chapter, trans === 'compare' ? compareLeft : trans, view)}
      <div class="chapter-head b-chh" id="ch-{bookNum}-{block.chapter}" data-chapter={block.chapter} data-title={titleText(title.text)}>
        <span class="b-chn">{block.chapter}</span>
        <div>
          {#if title.text}<p class="b-cht">{#if title.fn}<!-- eslint-disable-next-line svelte/no-at-html-tags -->{@html renderThird(title.text, title.fn, engMarks)}{:else}{curlyEnglish(title.text)}{/if}</p>{/if}
          <p class="b-chb">Chapter {block.chapter}{#if block.bekker && !nonBekker}{' · '}{block.bekker}{/if}</p>
        </div>
      </div>
    {:else}
    <div class="chapter-head" id="ch-{bookNum}-{block.chapter}">
      <span class="chapter-label">{#if bookLabel}<span class="chapter-book">{bookLabel},&nbsp;</span>{/if}Chapter {block.chapter}{#if chapterTitles[block.chapter ?? '']}: {chapterTitles[block.chapter ?? '']}{/if}</span>
      {#if block.bekker && !nonBekker}<span class="chapter-bekker">({block.bekker})</span>{/if}
    </div>
    {/if}
  {/snippet}

  <!-- One English column for a translation: the primary's flow (block.flow) or
       an overlay's (block.oflows[id]), as flowing prose with margin-floated
       Bekker numbers. The footnote/table-bearing translation ('third' slot)
       uses renderThird + clickable `[^N]` markers + diagram tables; the rest
       use plain highlightEng. Works for any number of translations. -->
  {#snippet bekkerNum(tick: Tick, transId: string, column: string)}
    {@const spied = joinColumns && view === 'english' && transId === (trans === 'compare' ? compareLeft : trans)}
    {@const columnAnchor = spied && tick.anchor ? `col-${tick.anchor}` : undefined}
    <span class="bk-num" use:watchBekkerTick={b} class:col-num={!!tick.column} class:approx={!tick.real}
      class:segment={!!columnAnchor} id={columnAnchor}
      data-bekker-column={tick.sourceColumn ?? column} data-bekker-line={tick.openRef ?? tick.n}
      data-bekker-open={tick.open ? '' : undefined}
      data-cite={spied && tick.sourceColumn && tick.n !== null ? `${tick.sourceColumn}${tick.n}` : undefined}>{tick.open ?? (tick.column && vw > 700 ? tick.column : tick.n)}</span>
  {/snippet}

  {#snippet transFlow(block: Block, transId: string, column: string)}
    {@const flow = openFlow(transId === engSlot?.id ? block.flow : (block.oflows[transId] ?? []), column, block, transId === engSlot?.id)}
    {#if flow.length}
      <!-- B heads the chapter with the title instead (chapterTitleB). -->
      {@const chTitle = b ? '' : importChapterTitle(transId, block.chapter)}
      <!-- An imported translation's chapter-opening title: a SIBLING before
           .overlay-prose, not its first child — (a) inside .overlay-prose it pushed
           the English prose one line below the Greek (John's review of
           631ff971); the Greek column gets a matching invisible spacer
           instead (see the .greek-col markup below), so Greek line 1 and
           English prose line 1 stay flush and the title takes its own space
           above; (b) the offset walkers (annotations.ts proseOffsetAt,
           emphasis-paint.ts proseText) root at col.querySelector('.overlay-prose')
           and exclude only .bk-num/.eng-table, so title text INSIDE
           .overlay-prose would leak into captured offsets — as a sibling they
           never see it, keeping the render-only/no-offset-shift guarantee
           structural. -->
      {#if chTitle}<div class="overlay-chapter-title">{#if fnTransIds.has(transId)}<!-- eslint-disable-next-line svelte/no-at-html-tags -->{@html renderThird(chTitle, transId, engMarks)}{:else}{b ? curlyEnglish(chTitle) : chTitle}{/if}</div>{/if}
      {#if fnTransIds.has(transId)}
        <div
          class="overlay-prose"
          on:mouseover={onFootnoteOver}
          on:mouseout={onFootnoteOut}
          on:focus={onFootnoteFocus}
          on:blur={onFootnoteBlur}
          on:focusin={onFootnoteFocus}
          on:focusout={onFootnoteBlur}
          on:click={onFootnoteClick}
          on:keydown={onFootnoteClick}
          role="presentation"
        >
          {#each attachTicks(flow, new Set((block.otables[transId] ?? []).map(t => `${t.column ?? ''}:${t.n}`))) as part}
            {#if part.text === '\n'}
              <svelte:element this={b ? 'span' : 'br'} class="para-br" />
            {:else if part.text !== null}
              <span class="bk-seg"
                >{#if part.tick}{@render bekkerNum(part.tick, transId, column)}{/if}<!-- eslint-disable-next-line svelte/no-at-html-tags -->{@html linkHtml(renderThird(part.text, transId, engMarks), transId, linksOn)}</span>
            {:else if part.para}
              <svelte:element this={b ? 'span' : 'br'} class="para-br" />
            {:else}
              {@render bekkerNum(part, transId, column)}
              {#each (block.otables[transId] ?? []).filter(t => t.n === part.n && (!part.sourceColumn || t.column === part.sourceColumn)) as tbl}
                <table class="eng-table"><tbody>
                  {#each tbl.rows as trow}
                    <tr>{#each trow as cell}<td>{b ? curlyEnglish(cell) : cell}</td>{/each}</tr>
                  {/each}
                </tbody></table>
              {/each}
            {/if}
          {/each}
        </div>
      {:else}
        <div class="overlay-prose">
          {#each attachTicks(flow) as part}
            {#if part.text === '\n'}
              <svelte:element this={b ? 'span' : 'br'} class="para-br" />
            {:else if part.text !== null}
              <span class="bk-seg"
                >{#if part.tick}{@render bekkerNum(part.tick, transId, column)}{/if}<!-- eslint-disable-next-line svelte/no-at-html-tags -->{@html linkHtml(highlightEng(part.text, engMarks), transId, linksOn)}</span>
            {:else if part.para}
              <svelte:element this={b ? 'span' : 'br'} class="para-br" />
            {:else}
              {@render bekkerNum(part, transId, column)}
            {/if}
          {/each}
        </div>
      {/if}
    {/if}
  {/snippet}

  {#if leveledRows.length}
    <!-- Where each Bekker pair meets the English: readingPoint(0), a third down the window. -->
    <i class="lc-caret lc-caret-l" aria-hidden="true" style="top: {levelViewport * READ}px"></i>
    <i class="lc-caret lc-caret-r" aria-hidden="true" style="top: {levelViewport * READ}px"></i>
  {/if}
  <div class="reader-body view-{view} trans-{trans}" role="main"
    bind:this={readerBody}
    class:b-text={b}
    class:full-greek={b && fullGreek && fullGreekFits && !runningGreek}
    class:running-greek={b && runningGreek}
    class:wp-over={b && wpOver}
    data-body={b ? '' : undefined}
    data-view={b ? view : undefined}
    data-gfont={b ? gfont : undefined}
    data-efont={b ? efont : undefined}
    on:keydown={onTextKey}
    use:linkPointer={linksOn}
    class:busse={busse}
    class:chapter-section={chapterSection}
    class:word-open={!!popup}
    style={b ? `--fs:${fsScale};--lh:${lhScale};--cw:${colScale}` : `--fs-greek:${fsGreek}rem;--fs-english:${fsEng}rem;--lh-greek:${lhGreek};--lh-english:${lhEng};--colw-scale:${colScale};--fs-scale:${fsScale}${greekTrack ? `;--greek-track:${greekTrack}px` : ''}`}
    on:copy={handleCopy}>
    <!-- Print-only masthead (hidden on screen): author eyebrow, work title with
         its Greek title alongside, and the source citation. It leads the
         printed page, above B's book head. -->
    <div class="print-head" aria-hidden="true">
      <div class="print-eyebrow">{workMeta?.author ?? 'Aristotle'}</div>
      <div class="print-titleline">
        <span class="print-title">{workMeta?.title ?? ''}</span>
        {#if workMeta?.greekTitle}<span class="print-title-gk">{workMeta.greekTitle}</span>{/if}
      </div>
      {#if printCite}<div class="print-cite">{printCite}</div>{/if}
    </div>
    {#if b}
      <!-- The book head: the work, the book, the Greek title and the English
           translators. Never the Greek edition (R-R1); print keeps it. -->
      <header class="b-bookh">
        {#if workMeta && workMeta.books > 1}
          <p class="b-bk-k">{workMeta.title}</p>
          <h1 class="b-bk-t"><span class="sr-only">{workMeta.title}, </span>{bookLabel}</h1>
        {:else}
          <h1 class="b-bk-t">{workMeta?.title ?? ''}</h1>
        {/if}
        {#if workMeta?.greekTitle || englishLine}
          <p class="b-bk-s">{#if workMeta?.greekTitle}<span lang="grc">{workMeta.greekTitle}{#if workMeta.books > 1}{' '}{greekBookLetter(workBookLabel(workMeta, bookNum))}{/if}</span>{/if}{#if workMeta?.greekTitle && englishLine}{' · '}{/if}{#if englishLine}English: {englishLine}{/if}</p>
        {/if}
      </header>
    {:else}
    <div class="reader-controls">
      {#if liveChapter}
        <span class="rc-context">{liveChapter}</span>
      {/if}
      <div class="rc-cite">
        {#if view === 'greek'}
          {#if greekSrc}<span class="rc-greek">{plainFull(greekSrc.full)}</span>{/if}
        {:else if trans === 'compare'}
          {#if view === 'both'}<span class="rc-col-spacer" aria-hidden="true"></span>{/if}
          <span class="rc-col-name">{citeShort(transById(compareLeft))}</span>
          <span class="rc-col-name">{citeShort(transById(compareRight))}</span>
        {:else if view === 'both'}
          <span class="rc-pair">{pairText}</span>
        {:else if selectedTrans}
          <span class="rc-full">{selectedTrans.name}</span>
        {/if}
      </div>
      <div class="rc-controls">
        {#if view !== 'greek' && translations.length === 1}
          <span class="rc-trans-abbr">{citeShort(translations[0])}</span>
        {/if}
        {#if translations.length > 1}
          <!-- Desktop translation picker, beside the view toggle. On mobile this
               is hidden (see global.css) and the same control lives in the
               ⚙ Settings sidebar instead. -->
          <select class="rc-trans-select" value={pickValue} on:change={onPick} aria-label="English translation">
            {#each translations as t}
              <option value={t.id}>{t.name}</option>
            {/each}
          </select>
        {/if}
        <!-- Desktop only — on mobile these live in the ⚙ Settings sidebar. -->
        <div class="rc-desktop-controls">
          {@render viewToggle()}
          {@render printControl()}
        </div>
      </div>
    </div>
    {/if}
    {#if hasApproxTicks && !busse && !b}
      <!-- The estimate disclaimer stays one click away, not a paragraph of
           front matter: the honesty lives in the ticks themselves (upright vs
           italic grey); this explains the convention on demand. -->
      <div class="bekker-info">
        <button
          type="button"
          class="bekker-info-btn"
          aria-expanded={bekkerInfoOpen}
          on:click|stopPropagation={() => (bekkerInfoOpen = !bekkerInfoOpen)}
        >ℹ︎ Bekker numbers</button>
        {#if bekkerInfoOpen}
          <div class="bekker-info-pop" role="note" transition:fade={{ duration: 120 }}>
            Greek line numbers are exact. The numbers beside the English were
            placed by AI models, according to scholarly rules developed from
            human review of multiple translations against the Greek.
            <span class="bk-fixed">Upright</span> numbers stand next to the
            words that translate the start of the Greek line; if a translation
            has a different word order, they may be off by a few words. A
            <span class="bk-approx">grey italic</span> number is an estimate.
            When citing a line of English, we still recommend checking it
            against the Greek.
          </div>
        {/if}
      </div>
    {/if}
    {#each displaySegments as {seg, blocks, key} (key)}
      {@const leadChapter = blocks[0]?.chapter ? blocks[0] : null}
      <div class="segment" id={joinColumns && blocks[0].sources?.[0].bi ? undefined : `col-${seg.column}`}>
        <!-- A chapter that opens this column heads the segment, ABOVE the column
             reference (the column ref is a marker within the chapter, not a
             heading over it). Mid-column chapter starts render inline below. -->
        {#if leadChapter}{@render chapterHead(leadChapter)}{/if}
        {#if !nonBekker && !b}
          <div class="seg-ref">
            {seg.column}
          </div>
        {/if}

        {#each blocks as block, bi}
          <!-- A translation's own chapter title heads ONE column (its own), so
               every other column in the row must be pushed down by the same
               height or its first line rides up beside the title instead of
               beside the prose — what John caught at 1094a1, where Ross's
               line 1 sat level with Ostwald's chapter heading. Each column
               without a title of its own here therefore gets an invisible
               copy of a neighbour's (the `.overlay-chapter-title-*` classes in
               global.css). Same gates as the visible title in transFlow
               (chapter start + that translation's flow present here); skipped
               in greek-only view (no title shown → no gap). -->
          {@const leftTransId = trans === 'compare' ? compareLeft : trans}
          {@const leftFlow = leftTransId === engSlot?.id ? block.flow : (block.oflows[leftTransId] ?? [])}
          {@const leftTitle = !b && view !== 'greek' && leftFlow.length ? importChapterTitle(leftTransId, block.chapter) : ''}
          {@const rightFlow = trans === 'compare' ? (compareRight === engSlot?.id ? block.flow : (block.oflows[compareRight] ?? [])) : []}
          {@const rightTitle = !b && trans === 'compare' && view !== 'greek' && rightFlow.length ? importChapterTitle(compareRight, block.chapter) : ''}
          <!-- The Greek column answers to whichever column has a title; either
               is one line high there (width:0 + nowrap — see the class). -->
          {@const greekSpacerTitle = leftTitle || rightTitle}
          {#if block.chapter && !(bi === 0 && leadChapter)}
            {@render chapterHead(block)}
          {/if}
          <div class="seg-row" class:b-row={b} data-chapter={block.currentChapter} style={b ? `--n:${view === 'greek' ? 1 : (view === 'both' ? 1 : 0) + (trans === 'compare' ? 2 : 1)}` : undefined}>
            <!-- Greek column -->
            <div class="greek-col" class:b-gc={b} lang="grc">
              <div class="lc-content">
                {#if greekSpacerTitle}<div class="overlay-chapter-title overlay-chapter-title-spacer" aria-hidden="true">{titleText(greekSpacerTitle)}</div>{/if}
                {#if block.sources}
                  {#each block.sources as source}
                    <div class="column-lines" id={source.bi === 0 && source.seg.column !== seg.column && view !== 'english' ? `col-${source.seg.column}` : undefined}>
                      {@render greekLines(source.seg, source.block, source.bi)}
                    </div>
                  {/each}
                {:else}
                  {@render greekLines(seg, block, bi)}
                {/if}
              </div>
            </div>

            <!-- English column: the selected translation (single view), or the
                 left compare column. Prose laid out beside its Bekker-line
                 gutter — real anchors full weight, estimates lighter/italic. -->
            <div class="english-col" class:b-ec={b} data-trans={trans === 'compare' ? compareLeft : trans} data-t={b && trans === 'compare' ? transById(compareLeft)?.short : undefined}>
              <div class="lc-content">
                {#if trans === 'compare'}<div class="col-label">{transById(compareLeft)?.short ?? 'English'}</div>{/if}
                <!-- A joined column with no English tick here: its link lands at the row. -->
                {#if joinColumns && view === 'english'}{#each block.anchorless?.[trans === 'compare' ? compareLeft : trans] ?? [] as col}<span class="col-anchor" id={`col-${col}`}></span>{/each}{/if}
                <!-- No title of its own, but the right column has one: take the
                     gap at this column's own width so it wraps to the same
                     height the visible title does. A column with no prose in
                     this block gets nothing: there is no first line to hold
                     level, and a gap would only stretch an empty cell. -->
                {#if leftFlow.length && !leftTitle && rightTitle}<div class="overlay-chapter-title overlay-chapter-title-gap" aria-hidden="true">{titleText(rightTitle)}</div>{/if}
                {@render transFlow(block, trans === 'compare' ? compareLeft : trans, seg.column)}
                <!-- Inline diagrams ([[figN]] markers), e.g. the Tree of Porphyry.
                     Corpus HTML like a footnote, so it takes the same sanitizer
                     the footnote and endnote panels apply before {@html}. -->
                {#if busse && view !== 'greek' && block.figs.length}
                  {#each block.figs as fig}
                    {#if figuresData[String(fig)]}<!-- eslint-disable-next-line svelte/no-at-html-tags -->{@html b ? curlyEnglishHtml(sanitizeHtml(figuresData[String(fig)])) : sanitizeHtml(figuresData[String(fig)])}{/if}
                  {/each}
                {/if}
              </div>
            </div>

            <!-- Right compare column: the second chosen translation beside the
                 first (hidden in Greek-only). -->
            {#if trans === 'compare' && view !== 'greek'}
              <div class="overlay-col" class:b-ec={b} data-trans={compareRight} data-t={b ? transById(compareRight)?.short : undefined}>
                <div class="col-label">{transById(compareRight)?.short ?? ''}</div>
                <!-- Same counterweight the other way: Ross carries no titles,
                     so Ostwald's heading would otherwise leave Ross's line 1
                     riding a line high. -->
                {#if rightFlow.length && !rightTitle && leftTitle}<div class="overlay-chapter-title overlay-chapter-title-gap" aria-hidden="true">{titleText(leftTitle)}</div>{/if}
                {@render transFlow(block, compareRight, seg.column)}
              </div>
            {/if}

            <!-- Analytical sidenotes (Owen's marginal notes), floated into a
                 right rail on desktop; on mobile they fall inline below the
                 English (hidden in Greek-only view). -->
            {#if busse && view !== 'greek' && block.sidenotes.length}
              <aside class="sidenote-rail">
                {#each block.sidenotes as sn}
                  {#if sidenotesData[String(sn)]}<p class="sidenote">{sidenotesData[String(sn)]}</p>{/if}
                {/each}
              </aside>
            {/if}
          </div>
        {/each}
      </div>
    {/each}
  </div>
{/if}

{#snippet transList()}
  <ul class="b-pick">
    {#each translations as t (t.id)}
      <li><button type="button" aria-pressed={primaryId === t.id} on:click={() => pickPrimary(t.id)}><span>{whoOf(t.name)}</span>{#if pubOf(t.name)}<small>{pubOf(t.name)}</small>{/if}{#if b && t.wordLinks?.includes(bookNum)}<small class="wl-n">{LINKS_LONG} (experimental)</small>{/if}</button></li>
    {/each}
  </ul>
  {#if canCompare}
    <p class="b-mk">Beside it</p>
    <p class="b-cmps">{#each translations.filter((t) => t.id !== primaryId) as t (t.id)}<button type="button" aria-pressed={besideId === t.id} on:click={() => pickBeside(t.id)}>{t.short}</button>{/each}<button type="button" aria-pressed={!besideId} on:click={() => pickBeside('')}>None</button></p>
  {/if}
{/snippet}

{#if b}
  {#if pickerOpen && translations.length > 1}
    <div class="b-menu b-pk" style="top:{menuAt.top}px;right:{menuAt.right}px" role="group" aria-label="Translation">
      <p class="b-mk">Translation</p>
      {@render transList()}
    </div>
  {/if}
  {#if showLevelNotice}
    <div class="b-new" style="top:{noticeAt.top}px;right:{noticeAt.right}px;--b-new-arrow:{noticeAt.arrow}px">
      <button type="button" class="b-new-go" on:click={openSettings}>{noticeText}</button>
      <button type="button" class="b-new-x" aria-label="Dismiss" on:click={closeLevelNotice}>✕</button>
    </div>
  {/if}
  {#if settingsOpen}
    <div class="b-menu b-aa" style={vw <= 700 ? `top:${menuAt.top}px;left:12px;right:12px` : `top:${menuAt.top}px;right:${menuAt.right}px`} role="group" aria-label="Text and view settings">
      <div class="b-seg wide" role="group" aria-label="Reading view">
        {#each ['greek', 'both', 'english'] as v}
          <button type="button" aria-pressed={view === v} on:click={() => setView(v as View)}>{v[0].toUpperCase() + v.slice(1)}</button>
        {/each}
      </div>
      {#if linksOffered}
        <div class="wl-set">
          <label class="b-chk"><input type="checkbox" bind:checked={linksEnabled} on:change={saveLinks} /><span>{LINKS_SHORT}</span></label>
          {#if linksEnabled}
            <dl class="wl-key">
              <div><dt data-wl="lit">art</dt><dd>Literal: the Greek word’s own meaning</dd></div>
              <div><dt data-wl="loose">or applied science</dt><dd>Loose: the translator’s phrasing</dd></div>
              <div><dt data-wl="sup">the activity</dt><dd>Supplied: added in English</dd></div>
            </dl>
            {#if linksFailed}<p class="wl-fail" role="status">The links could not be loaded. Turn this off and on to try again.</p>{/if}
            <a class="wl-more" href={linksAbout}>About {LINKS_LONG}</a>
          {/if}
        </div>
      {/if}
      <p class="b-mk">Greek font</p>
      <div class="b-seg wide b-gf" role="group" aria-label="Greek font">
        {#each GFONTS as [id, label, fam] (id)}
          <button type="button" aria-pressed={gfont === id} style="font-family:{fam}" on:click={() => setGFont(id)}>{label} <span lang="grc">αβγ</span></button>
        {/each}
      </div>
      <p class="b-mk">English font</p>
      <div class="b-seg wide b-gf" role="group" aria-label="English font">
        {#each EFONTS as [id, label, fam] (id)}
          <button type="button" aria-pressed={efont === id} style="font-family:{fam}" on:click={() => setEFont(id)}>{label} <span lang="en">Abc</span></button>
        {/each}
      </div>
      {#if vw <= 700 && translations.length > 1}
        <p class="b-mk">Translation</p>
        {@render transList()}
      {/if}
      <label class="b-sl"><span>Text size</span><output>{Math.round(fsScale * 100)}%</output><input type="range" min="0.75" max="1.4" step="0.05" bind:value={fsScale} on:change={saveFs} /></label>
      <label class="b-sl"><span>Line spacing</span><output>{Math.round(lhScale * 100)}%</output><input type="range" min="0.8" max="1.4" step="0.05" bind:value={lhScale} on:change={saveLh} /></label>
      {#if vw > 700}
        <label class="b-sl"><span>Column width</span><output>{Math.round(colScale * 100)}%</output><input type="range" min="0.75" max="1.3" step="0.05" bind:value={colScale} on:change={saveColw} /></label>
        {#if !runningGreek}<label class="b-chk b-full-greek" data-view={view}><input type="checkbox" bind:checked={fullGreek} on:change={saveFullGreek} /><span>Full Greek lines</span></label>{/if}
      {/if}
      {#if view !== 'english'}
        <p class="b-mk">Greek lines</p>
        <div class="b-seg wide b-gf" role="group" aria-label="Greek lines">
          <button type="button" aria-pressed={!runningGreek} on:click={() => { runningGreek = false; saveRunningGreek(); }}>Line by line</button>
          <button type="button" aria-pressed={runningGreek} on:click={() => { runningGreek = true; saveRunningGreek(); }}>Continuous prose</button>
        </div>
      {/if}
      {#if vw >= 961}
        <p class="b-mk">Word panel</p>
        <div class="b-seg wide b-gf" role="group" aria-label="Word panel">
          <button type="button" aria-pressed={!wpOver} on:click={() => setWp(false)}>Keep English visible</button>
          <button type="button" aria-pressed={wpOver} on:click={() => setWp(true)}>Over text</button>
        </div>
      {/if}
      {#if view === 'both' && levelAnchors?.length}
        <label class="b-chk"><input type="checkbox" bind:checked={levelEnabled} on:change={saveLevel} /><span>Level columns</span></label>
      {/if}
      <label class="b-chk"><input type="checkbox" bind:checked={citeCopy} on:change={saveCiteCopy} /><span>Add the citation when I copy Greek</span></label>
      <p class="b-aa-f">
        <button type="button" aria-expanded={chaptersInBook.length > 1 ? printMenuOpen : undefined} on:click={() => { if (chaptersInBook.length > 1) printMenuOpen = !printMenuOpen; else printReader(); }}>Print</button>
        <button type="button" on:click={() => { closeSettings(); window.dispatchEvent(new CustomEvent('open-help')); }}>Help</button>
        <button type="button" on:click={resetSettings}>Reset</button>
      </p>
      {#if printMenuOpen && chaptersInBook.length > 1}
        <ul class="b-prn">
          <li><button type="button" on:click={() => { printMenuOpen = false; closeSettings(); printReader(); }}>{bookLabel || 'All chapters'}</button></li>
          {#each chaptersInBook as ch}
            <li><button type="button" on:click={() => { printMenuOpen = false; closeSettings(); printSingleChapter(ch); }}>Chapter {ch}</button></li>
          {/each}
        </ul>
      {/if}
    </div>
  {/if}
{:else}
<aside class="settings-sidebar" class:open={settingsOpen} aria-label="Reader settings" aria-hidden={!settingsOpen} inert={!settingsOpen}>
  <div class="settings-head">
    <span class="settings-title">Settings</span>
    <button type="button" class="settings-close" on:click={closeSettings} aria-label="Close settings">×</button>
  </div>
  <div class="settings-body">
    <!-- Mobile-only: on desktop the view toggle and print control live in the
         reader header (see .settings-mobile-only in global.css). -->
    <div class="settings-section settings-mobile-only">
      <div class="settings-section-label">View</div>
      {@render viewToggle()}
    </div>
    {#if translations.length > 1}
      <!-- Mobile-only: on desktop the picker sits beside the view toggle in the
           header (see .settings-trans in global.css). -->
      <div class="settings-section settings-trans">
        <div class="settings-section-label">Translation</div>
        <!-- svelte-ignore a11y-label-has-associated-control -->
        <label>
          <select class="settings-select" value={pickValue} on:change={onPick} aria-label="English translation">
            {#each translations as t}
              <option value={t.id}>{t.name}</option>
            {/each}
          </select>
        </label>
      </div>
    {/if}
    {#if canCompare}
      <!-- Mode lives HERE, not in the picker: the dropdowns choose WHICH
           translation, this chooses single vs side-by-side comparison. -->
      <div class="settings-section">
        <div class="settings-section-label">Translations</div>
        <label class="settings-mode-row">
          <input
            type="radio"
            name="trans-mode"
            checked={trans !== 'compare'}
            on:change={() => setTrans(lastSingle)}
          />
          <span>Single translation</span>
        </label>
        <label class="settings-mode-row">
          <input
            type="radio"
            name="trans-mode"
            checked={trans === 'compare'}
            on:change={() => setTrans('compare')}
          />
          <span>Compare two translations</span>
        </label>
      </div>
    {/if}
    {#if canCompare && trans === 'compare'}
      <!-- Compare pair: which two translations sit side by side. -->
      <div class="settings-section">
        <div class="settings-section-label">Compare</div>
        <!-- svelte-ignore a11y-label-has-associated-control -->
        <label class="settings-compare-row">
          <span class="settings-compare-side">Left</span>
          <select class="settings-select" bind:value={compareLeft} on:change={() => { saveCompare(); setTrans('compare'); }} aria-label="Compare left translation">
            {#each translations as t}
              <option value={t.id}>{t.name}</option>
            {/each}
          </select>
        </label>
        <!-- svelte-ignore a11y-label-has-associated-control -->
        <label class="settings-compare-row">
          <span class="settings-compare-side">Right</span>
          <select class="settings-select" bind:value={compareRight} on:change={() => { saveCompare(); setTrans('compare'); }} aria-label="Compare right translation">
            {#each translations as t}
              <option value={t.id}>{t.name}</option>
            {/each}
          </select>
        </label>
      </div>
    {/if}

    <div class="settings-section settings-mobile-only">
      <div class="settings-section-label">Print</div>
      {@render printControl()}
    </div>

    <div class="settings-section">
      <div class="settings-section-label">Text size</div>
      <label class="settings-slider">
        <div class="settings-slider-row">
          <span class="settings-slider-name">Size</span>
          <span class="settings-slider-val">{Math.round(fsScale * 100)}%</span>
        </div>
        <input type="range" min="0.75" max="1.4" step="0.05" bind:value={fsScale} on:change={saveFs} aria-label="Text size" />
      </label>
    </div>

    <div class="settings-section">
      <div class="settings-section-label">Line spacing</div>
      <label class="settings-slider">
        <div class="settings-slider-row">
          <span class="settings-slider-name">Spacing</span>
          <span class="settings-slider-val">{Math.round(lhScale * 100)}%</span>
        </div>
        <input type="range" min="0.8" max="1.4" step="0.05" bind:value={lhScale} on:change={saveLh} aria-label="Line spacing" />
      </label>
    </div>

    <div class="settings-section">
      <div class="settings-section-label">Column width</div>
      <label class="settings-slider">
        <div class="settings-slider-row">
          <span class="settings-slider-name">Width</span>
          <span class="settings-slider-val">{Math.round(colScale * 100)}%</span>
        </div>
        <input type="range" min="0.75" max="1.3" step="0.05" bind:value={colScale} on:change={saveColw} aria-label="Column width" />
      </label>
    </div>

    {#if view === 'both' && levelAnchors?.length}
      <div class="settings-section">
        <label class="settings-check-row">
          <span class="settings-check-name">Level columns</span>
          <span class="settings-pill">
            <input type="checkbox" bind:checked={levelEnabled} on:change={saveLevel} aria-label="Level columns" />
            <span class="settings-pill-track"></span>
            <span class="settings-pill-thumb"></span>
          </span>
        </label>
      </div>
    {/if}

    <div class="settings-section">
      <div class="settings-section-label">Copying</div>
      <label class="settings-check-row">
        <span class="settings-check-name">
          Append citation on copy
          <span class="settings-check-hint">Greek selections only</span>
        </span>
        <span class="settings-pill">
          <input type="checkbox" bind:checked={citeCopy} on:change={saveCiteCopy} aria-label="Append citation when copying text" />
          <span class="settings-pill-track"></span>
          <span class="settings-pill-thumb"></span>
        </span>
      </label>
    </div>

    <div class="settings-section">
      <button type="button" class="settings-reset" on:click={resetSettings}>Reset to defaults</button>
    </div>
  </div>
</aside>

{#if settingsOpen}
  <!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions -->
  <div class="settings-backdrop" on:click={closeSettings} transition:fade={{ duration: 180 }}></div>
{/if}
{/if}

{#if popup}
  <WordPopup
    {work}
    {b}
    place={popupPlace}
    onStep={stepWord}
    token={popup.token}
    anchor={popup.anchor}
    onClose={closePopup}
    sheet={vw <= 700}
    fs={fsScale}
    head={readingTop}
    onSettled={onSheetSettled}
  />
{/if}

<svelte:window on:pointerdown={onDocPointerDown} on:pointermove={onLinksMove} on:pointerup={onLinksUp} on:pointercancel={() => { pressed = null; }} on:keydown={onLinksKey} on:scroll|passive={onLinksScroll} on:resize={onLinksScroll} on:beforeprint={() => releaseLight(true)} />

{#if linksOn}
  <p class="sr-only" aria-live="polite">{spoken}</p>
  {#if edge}
    <button type="button" class="wl-edge" style="left:{edge.left}px;{edge.up ? 'top' : 'bottom'}:{edge.at}px"
      aria-label="{edge.up ? 'Up' : 'Down'} to {edge.text}" on:click={followEdge}
      on:pointerenter={() => clearTimeout(hoverTimer)} on:pointerleave={onEdgeLeave}>{edge.up ? '↑' : '↓'} {edge.text}</button>
  {/if}
  {#if alone}<p class="wl-alone" aria-hidden="true" style="left:{alone.left}px;bottom:{alone.at}px">{alone.text}</p>{/if}
{/if}

{#if footnote}
  <FootnotePopup
    {work}
    n={footnote.n}
    transId={footnote.transId}
    {b}
    label={b ? `${transById(footnote.transId)?.short ?? ''}’s note` : ''}
    anchor={footnote.anchor}
    onClose={closeFootnote}
    onHoverIn={cancelFnClose}
    onHoverOut={scheduleFnClose}
  />
{/if}

{#if endnote}
  <EndnoteSidebar {work} n={endnote.n} transId={endnote.transId} onClose={closeEndnote} />
{/if}

{#if copyBtnPos}
  <!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions -->
  <button
    class="copy-cite-btn"
    style="left:{copyBtnPos.x}px;top:{copyBtnPos.y}px"
    on:mousedown|preventDefault
    on:click={clickCopyBtn}
    aria-label="Copy with citation"
    title="Copy with citation"
  >
    <svg width="13" height="13" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
      <path d="M4 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V2z"/>
      <path d="M0 4a2 2 0 0 1 2-2v10a2 2 0 0 0 2 2h8a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V4z"/>
    </svg>
    Copy
  </button>
{/if}
