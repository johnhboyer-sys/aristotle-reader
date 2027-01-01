<script lang="ts">
  import { onDestroy, onMount, tick } from 'svelte';
  import { fly } from 'svelte/transition';
  import { lookupWord, fetchLemmata, fetchLsjHeads,
    type Analysis, type LsjEntry, type LemmaRef, type LsjHead } from '../lib/data';
  import { classLine, lessLikelyFrom, withoutIndeclform } from '../lib/popup-class';
  import { betaToGreek } from '../lib/betacode';
  import { renderLsjEntry } from '../lib/html';
  import { parseInWords } from '../lib/proximity-sentence';
  import { sheetSwipe } from '../lib/sheet-swipe';
  import { entryHeight, wordRows, type WordRow } from '../lib/word-rows';

  export let work: string = 'EN';
  export let token: { t: string; k: string };
  export const anchor: { x: number; y: number } = { x: 0, y: 0 };
  export let onClose: () => void;
  // The B reader uses the compact word card.
  export let b = false;
  export let place = '';
  export let onStep: ((d: number) => void) | null = null;
  // The B reader on a phone: a small sheet at the foot, as tall as what it
  // holds (John, 1 January 2027). `fs` is the Aa text size, `head` the foot of
  // the page's head, and `onSettled` runs when the sheet has a word's height.
  export let sheet = false;
  export let fs = 1;
  export let head: () => number = () => 60;
  export let onSettled: () => void = () => {};
  // Compare mode uses a bottom sheet on tablets to keep the text full width.
  export let asSheet: boolean = false;
  // The search page on a desktop: the card in the rail's column, in the
  // page's flow (ruling 12, d24). The page gives the focus back to the word
  // on Close or Esc, and a click elsewhere leaves the card open.
  export let rail = false;
  // The search page on a phone: a sheet over the page, worded as the rail's
  // card (q09), and the page gives the focus back to the word, as it does
  // for the rail.
  export let searchSheet = false;
  $: worded = rail || searchSheet;

  let dialogEl: HTMLElement;
  let previousFocus: HTMLElement | null = null;
  let analyses: Analysis[] = [];
  let lsj: LsjEntry[] = [];
  let loading = true;
  let error = '';
  // Resolved synchronously at instantiation (this component only ever mounts
  // client-side, on a word click) so the intro transition picks the right
  // direction: mobile rises from the bottom, desktop slides in from the right.
  // Reading it in onMount would be too late — Svelte evaluates transition
  // params when the element mounts, before onMount runs.
  const isMobile = typeof window !== 'undefined'
    && window.matchMedia('(max-width: 680px)').matches;
  // Whether we render as a bottom sheet: always on phones, and on tablets when
  // the caller is in compare mode (asSheet) — matches the CSS in global.css.
  const asSheetHere = typeof window !== 'undefined'
    && (isMobile || (asSheet && window.matchMedia('(min-width: 681px) and (max-width: 1100px)').matches));
  // Honour the OS "reduce motion" setting: the fly-in is decorative, so collapse
  // it to an instant appearance. (The CSS @media query can't reach Svelte's JS
  // transitions, so it's gated here too.)
  const reduceMotion = typeof window !== 'undefined'
    && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Reactive on token.k: clicking another Greek word while the panel is open
  // swaps the analysis in place (no remount, no reflow). The request id guards
  // against out-of-order responses when the reader clicks quickly.
  let reqId = 0;
  $: loadWord(work, token.k);
  function loadWord(w: string, k: string) {
    const id = ++reqId;
    loading = true;
    error = '';
    analyses = [];
    lsj = [];
    lexId++;
    lookupWord(w, k, { withLsj: useLocalLexicon })
      .then(r => { if (id !== reqId) return; analyses = r.analyses; lsj = r.lsj; })
      .catch(e => { if (id !== reqId) return; error = String(e); })
      .finally(() => { if (id === reqId) loading = false; });
  }

  // ── The dictionary entry ────────────────────────────────────────────────
  // Served by grammata (grammar-site's deploy), not rendered here: one grammata
  // deploy updates every reader site. Do not vendor, proxy, pin or cache-bust
  // this URL — its deploys ARE the update mechanism — and do not style anything
  // inside the container: the widget's CSS comes from grammata's design system
  // and changes with it.
  // A build may name another address (a mirror of Grammata, or its own domain)
  // with PUBLIC_GRAMMATA_LOOKUP at BUILD time; app/src/components/LemmaPage.astro
  // reads the same parameter with the same default.
  const GRAMMATA_LOOKUP: string =
    import.meta.env.PUBLIC_GRAMMATA_LOOKUP || 'https://grammata.pages.dev/t8/lookup.js';
  // The desktop app uses bundled LSJ shards; the website uses Grammata.
  const useLocalLexicon =
    typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;

  type LookupFn = (
    word: string,
    el: HTMLElement,
    opts?: { lang?: string; key?: string },
  ) => Promise<void>;

  let lexLoader: Promise<LookupFn> | null = null;
  function loadLookup(): Promise<LookupFn> {
    // @vite-ignore keeps the remote specifier out of the bundle graph — Vite
    // cannot resolve an https: import at build time and would fail the build.
    if (!lexLoader) lexLoader = import(/* @vite-ignore */ GRAMMATA_LOOKUP).then(m => m.lookup);
    return lexLoader;
  }
  // Its own counter, not loadWord's: the two requests resolve independently and
  // a slow earlier entry must not land in the container after a newer click.
  let lexId = 0;

  // Headword + homograph letter for every LSJ key, so the website never pulls a
  // whole letter shard just to spell a word. Absent manifest = the betaToGreek
  // fallback below, which is why nothing here throws.
  let heads: Record<string, LsjHead> = {};
  fetchLsjHeads().then(m => { heads = m; }).catch(() => {});

  // The lemma-page manifest (loaded once, cached): lets each analysis card offer
  // a "see all N occurrences" link into /lemma/<slug>, but only for lemmata that
  // actually have a page. Absent manifest = no links, popup unchanged.
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  let lemmata: Record<string, LemmaRef> = {};
  fetchLemmata().then(m => { lemmata = m; }).catch(() => {});
  // ── Cards are keyed by DICTIONARY ENTRY, not by Morpheus lemma ──────────
  // An analysis can name several LSJ entries. Keying on the entry means its
  // parses join each of those entries' cards, no card ever names more than one
  // entry, and there is no unresolved-parent card that opens nothing.
  const DIALECTS = ['attic', 'epic', 'doric', 'ionic', 'aeolic', 'homeric'];

  // Aristotle is Attic, so Attic is the unmarked default and never printed (John's
  // ruling 2026-08-30). A form with NO Attic reading is worth doubting, so it
  // says what it IS limited to. Cuts on Attic's PRESENCE, not on how many
  // dialects are named: "(attic)" alone would otherwise flag (meaningless
  // here) and "(epic ionic)" would otherwise stay silent — exactly backwards.
  function splitParse(parse: string): { text: string; dialect: string } {
    const m = /\(([^)]*)\)\s*$/.exec(parse ?? '');
    if (!m) return { text: (parse ?? '').trim(), dialect: '' };
    const named = m[1].split(/\s+/).filter(w => DIALECTS.includes(w));
    if (named.length === 0) return { text: (parse ?? '').trim(), dialect: '' };
    const text = parse.slice(0, m.index).trim();
    if (named.includes('attic')) return { text, dialect: '' };
    return { text, dialect: named.length === 1 ? `${named[0]} only` : named.join(' ') };
  }

  // LSJ marks its own homographs — νέω (A), νέω (B) — in the entry text itself.
  // Read that, never derive it from the key's trailing digit: the digit
  // disagrees on real entries, and many numbered keys carry no letter at all,
  // which must show nothing rather than a letter LSJ never printed.
  function homograph(html: string | undefined): string {
    if (!html) return '';
    const m = /^\s*\S+\s*\(([A-Z])\)/.exec(html.replace(/<[^>]+>/g, ''));
    return m ? m[1] : '';
  }

  interface EntryCard {
    id: string;
    lsjKey: string;          // '' when this analysis names no LSJ entry
    // LSJ's headword when it prints this word inside another entry
    // (Λακεδαιμόνιος inside Λακεδαίμων, Analysis.page); '' otherwise.
    under: string;
    head: string;
    hom: string;             // LSJ's own homograph letter, '' when unmarked
    gloss: string;
    // Whether `gloss` came from an analysis naming this entry ALONE. An
    // analysis can fan out across several entries carrying the gloss of only
    // one of them, and first-wins then mislabels the rest.
    glossExact: boolean;
    // The Morpheus lemma is capitalised (Beta Code '*'): a name. Most names
    // have no LSJ entry and so ship no gloss; the card says what the blank is.
    properName: boolean;
    rows: { text: string; dialect: string }[];
    ref: LemmaRef | null;
    pos: string[];           // the classes of its readings (popup-class)
    unlikely: boolean;       // every reading is less likely in Aristotle
  }

  $: cards = (() => {
    const out: EntryCard[] = [];
    const byId = new Map<string, EntryCard>();
    for (const a of analyses) {
      const keys = a.lsj && a.lsj.length ? a.lsj : [''];
      // An analysis naming exactly one entry describes THAT entry; one naming
      // several is unresolved and its gloss belongs to none in particular.
      const exact = keys.length === 1;
      for (const k of keys) {
        const id = a.page ? `page:${a.page}` : k || `lemma:${a.lemma}`;
        let card = byId.get(id);
        if (!card) {
          // Manifest first (website: no shard fetched at all), then the shard
          // (an offline build, which has it in hand), then the transliteration.
          const meta = k ? heads[k] : undefined;
          const entry = k ? lsj.find(e => e.key === k) : undefined;
          card = {
            id,
            lsjKey: k,
            head: a.page ? lemmata[a.page]?.head || betaToGreek(a.page) : meta?.head || entry?.head || betaToGreek(a.lemma),
            under: '',
            hom: a.page ? '' : meta?.hom ?? homograph(entry?.html),
            gloss: a.gloss,
            glossExact: exact,
            properName: a.lemma.startsWith('*'),
            rows: [],
            ref: (a.page ? lemmata[a.page] : k && lemmata[k]) || null,
            pos: [],
            unlikely: true,
          };
          // Named only when it differs: LSJ heads `dianoe/w` διανοέομαι itself.
          if (a.page) {
            const host = meta?.head || entry?.head || lemmata[k]?.head || betaToGreek(k);
            if (host !== card.head) card.under = host;
          }
          byId.set(id, card);
          out.push(card);
        }
        // A later non-empty exact gloss wins. An empty exact clears a
        // fan-out gloss, but keeps an earlier exact gloss. A fan-out only
        // fills a blank card that has no exact gloss.
        if (exact) {
          if (a.gloss) card.gloss = a.gloss;
          else if (!card.glossExact) card.gloss = '';
          card.glossExact = true;
        } else if (!card.glossExact && !card.gloss && a.gloss) {
          card.gloss = a.gloss;
        }
        card.pos.push(...(a.pos ?? []));
        if (!a.unlikely) card.unlikely = false;
        const split = splitParse(a.parse);
        const row = { ...split, text: a.pos?.length ? withoutIndeclform(split.text) : split.text };
        // Drop rows this card already carries: an analysis naming several
        // entries repeats its parse into all of them.
        if ((row.text || row.dialect) && !card.rows.some(r => r.text === row.text && r.dialect === row.dialect)) {
          card.rows.push(row);
        }
      }
    }
    return out;
  })();
  // Less likely readings last, under their own line (U2).
  $: shown = lessLikelyFrom(cards);

  // Which card's entry is open. One at a time: the panel is narrow and the
  // reader came for one definition, not a stack. Nothing is fetched for a
  // reader who wanted only the parse.
  let openId = '';
  // Reset when the sidebar switches word in place, or the previous word's entry
  // would sit open under a new set of cards.
  $: if (token) openId = '';

  function toggleCard(card: EntryCard, el: HTMLElement | undefined) {
    openId = openId === card.id ? '' : card.id;
    if (openId && !useLocalLexicon && el) renderLexicon(el, card.head, card.lsjKey);
  }

  const renderLexicon = (el: HTMLElement, word: string, key: string) => lookUp(el, word, key, ++lexId);
  // `my` is the request these entries belong to; a newer one takes over.
  async function lookUp(el: HTMLElement, word: string, key: string, my: number) {
    try {
      const lookup = await loadLookup();
      if (my !== lexId) return;
      // PASS THE KEY, never the surface form. A surface form makes the widget
      // re-analyse from scratch and discard the disambiguation already done
      // here — εἰσὶ returns ἵημι, εἰμί and εἶμι, so the entry under a card
      // reading "εἰμί" would be a different verb. With a key it skips its own
      // analysis entirely, and the word argument is ignored.
      await lookup(key ? '' : word, el, key ? { lang: 'grc', key } : { lang: 'grc' });
      // Re-checked after the await: the reader may have moved on mid-render.
      if (my !== lexId) return;
    } catch (e) {
      // A failed module load is the only case the widget cannot report itself
      // (it renders its own loading, not-found and network-failure states).
      if (my === lexId) el.textContent = 'Word data is not available here.';
      console.error('[grammata] lookup failed', e);
    }
  }

  // ── The phone's sheet ───────────────────────────────────────────────────
  $: small = b && sheet;
  $: rows = small ? wordRows(shown.cards) : [];
  // The entry is a panel over the sheet's top edge: the sheet and the passage
  // stay where they are. Its height is settled before anything is fetched, so
  // a late entry moves nothing either.
  let openRow = -1;
  let entryH = 0;
  let entryEl: HTMLElement | null = null;
  let rowsEl: HTMLElement | null = null;
  $: if (token || !small) openRow = -1;
  // While a word loads the sheet keeps the height it had, rather than blink.
  let keep = 0;
  $: if (small && loading) keep = dialogEl?.offsetHeight ?? 0;
  $: if (small && !loading) settle(token);
  // The word in a sentence, for a screen reader: said when the sheet turns to
  // another word, since the focus stays on the button that turned it.
  let spoken = '';
  let settledOnce = false;
  async function settle(t: typeof token) {
    await tick();
    if (t !== token || loading || !dialogEl) return;
    if (settledOnce) spoken = `${t.t}: ${rows.map(r => `${r.head}, ${r.gloss}, ${r.rows.map(x => x.text).join(', ')}`).join('; ') || error || place}`;
    settledOnce = true;
    onSettled();
  }
  // Closing the entry from inside it gives the focus back to its button.
  function shutEntry() {
    const inside = !!entryEl?.contains(document.activeElement);
    openRow = -1;
    lexId++;
    if (inside) dialogEl?.querySelector<HTMLElement>('.b-sh-lsj')?.focus({ preventScroll: true });
  }
  const hasEntry = (r: WordRow<EntryCard>) => !useLocalLexicon || r.cards.some(c => c.lsjKey);

  async function toggleRow(i: number) {
    if (i === openRow || !rows[i]) { shutEntry(); return; }
    const wordFoot = document.querySelector('.reader-body .tok.active')?.getClientRects()[0]?.bottom ?? 0;
    entryH = entryHeight(window.innerHeight - dialogEl.offsetHeight, head(), wordFoot);
    openRow = i;
    const my = ++lexId, cards = rows[i].cards;
    await tick();
    if (useLocalLexicon || my !== lexId || !entryEl) return;
    const mounts = entryEl.querySelectorAll<HTMLElement>('.grammata-mount');
    await Promise.all(cards.map((c, n) => mounts[n] && lookUp(mounts[n], c.head, c.lsjKey, my)));
  }

  // `_at` is the word and entry the sheet shows: a swipe meant for one is
  // called off when another takes its place.
  function swipe(el: HTMLElement, _at: unknown[]) {
    const s = sheetSwipe(el, {
      entry: () => entryEl, rows: () => rowsEl, close: onClose, closeEntry: shutEntry,
      openEntry: () => { if (rows[0] && hasEntry(rows[0])) toggleRow(0); },
    });
    return { update: s.reset, destroy: s.destroy };
  }
  $: showing = [token, openRow];

  // A tap on the passage closes the sheet. An iPhone may send no click for
  // plain text, so the pointer is read; a scroll, a drag or a long press is no tap.
  let press: { x: number; y: number; at: number; scroll: number } | null = null;
  function onPress(e: PointerEvent) {
    press = small && e.isPrimary && outside(e.target) ? { x: e.clientX, y: e.clientY, at: performance.now(), scroll: window.scrollY } : null;
  }
  function onRelease(e: PointerEvent) {
    const p = press;
    press = null;
    if (!p || !outside(e.target) || Math.hypot(e.clientX - p.x, e.clientY - p.y) > 10) return;
    if (Math.abs(window.scrollY - p.scroll) > 2 || performance.now() - p.at > 500 || window.getSelection()?.toString()) return;
    onClose();
  }

  function onKey(e: KeyboardEvent) {
    if (b && (e.defaultPrevented || document.querySelector('.b-aa, .b-pk, .b-toc:not([hidden]), .b-bkm[open]'))) return;
    if (e.key !== 'Escape') return;
    if (openRow >= 0) shutEntry(); else onClose();
  }

  // Close on a completed click outside the panel — EXCEPT on a Greek token,
  // whose own click handler swaps the popup to the new word. (A blocking
  // backdrop here would swallow that click and force close-then-reopen, with
  // two page reflows; see the bug report of 2026-07-29.) A click, not a
  // pointerdown: on touch screens a scroll drag begins with a press on the
  // text, and that must not dismiss the panel.
  // Clicks inside the reader's other overlays (command palette, footnote
  // popup body, settings, help, the copy-citation button) belong to those
  // layers — the word panel must not treat them as "outside" and vanish
  // behind them. The footnote MARKER and the Bekker-info toggle are NOT in
  // the list: John's ruling 2026-07-29 — a click that raises another popup
  // (footnote, Bekker note, print menu) closes the word panel. Their
  // handlers stopPropagation(), which is why the listener below runs in the
  // capture phase — a bubble listener would never see those clicks.
  const KEEP_OPEN =
    '.word-sidebar, .b-side, .tok, .cp-backdrop, .footnote-popup, '
    + '.settings-sidebar, .settings-backdrop, '
    + '.help-modal, .help-backdrop, .copy-cite-btn, .wl-edge';
  const outside = (target: EventTarget | null) =>
    target instanceof Element && !target.closest(KEEP_OPEN) && !(b && target.closest('.b-rh, .b-menu'));
  function onOutsideClick(e: MouseEvent) {
    if (rail) return;
    const t = e.target as HTMLElement | null;
    if (!t || !outside(t)) return;
    // Another word of the hits: the page moves the card to it.
    if (searchSheet && t.closest('button.gw')) return;
    // A text-selection drag ends in a click on the ancestor; selecting Greek
    // (e.g. for the append-citation copy) must not dismiss the panel. (A later
    // unrelated click clears the selection at mousedown, so a lingering
    // selection does not pin the panel open.)
    if (window.getSelection()?.toString()) return;
    onClose();
  }

  onMount(() => {
    previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    setTimeout(() => dialogEl?.focus({ preventScroll: true }), 0);
  });

  onDestroy(() => {
    if (rail || searchSheet) return;
    // preventScroll: the reader pins its own scroll position across the close
    // reflow; letting focus() scroll to the old word snaps the page around.
    previousFocus?.focus({ preventScroll: true });
  });
</script>

<svelte:window on:keydown={onKey} on:click|capture={onOutsideClick} on:pointerdown|capture={onPress} on:pointerup|capture={onRelease} />

<!-- Desktop: slide-in sidebar. Mobile / tablet-compare: bottom sheet. Both via CSS. -->
{#if small}
<aside
  class="b-side b-sheet"
  class:b-sheet-entry={openRow >= 0}
  bind:this={dialogEl}
  use:swipe={showing}
  style="--fs:{fs}{loading && keep ? `;min-height:${keep}px` : ''}"
  role="dialog"
  aria-label="Word: {token.t}"
  aria-busy={loading}
  tabindex="-1"
>
  {#if openRow >= 0 && rows[openRow]}
    {@const row = rows[openRow]}
    <div class="b-sh-clip">
      <!-- svelte-ignore a11y-no-noninteractive-tabindex -- it scrolls, and a keyboard has to reach it -->
      <section class="b-sh-entry" bind:this={entryEl} style="height:{entryH}px" aria-label="LSJ entry: {row.head}" tabindex="0">
        <p class="b-sh-place"><span lang="grc">{token.t}</span>{#if place}{' '}· {place}{/if}</p>
        {#each row.cards as card (card.id)}
          <div class="b-sh-e">
            {#if rows.length > 1 && card.ref}<p class="b-sh-uses"><a href={`${base}/lemma/${card.ref.slug}/`}>{card.ref.count.toLocaleString()} times in Aristotle</a></p>{/if}
            {#if card.ref?.distinctiveness_label}<p class="b-dist">{card.ref.distinctiveness_label}</p>{/if}
            {#if useLocalLexicon}
              {#if card.lsjKey && lsj.find(e => e.key === card.lsjKey)}
                <!-- eslint-disable-next-line svelte/no-at-html-tags -- sanitized by renderLsjEntry -->
                {@html renderLsjEntry(lsj.find(e => e.key === card.lsjKey)!.html, { base })}
              {/if}
            {:else}
              <div class="grammata-mount"></div>
            {/if}
          </div>
        {/each}
      </section>
    </div>
  {/if}
  <p class="sr-only" role="status">{spoken}</p>
  <div class="b-sh-top">
    {#if rows.length && hasEntry(rows[0])}
      <button type="button" class="b-sh-grab" aria-expanded={openRow >= 0} aria-label={openRow >= 0 ? 'Hide the LSJ entry' : 'Show the LSJ entry'} on:click={() => toggleRow(openRow >= 0 ? openRow : 0)}></button>
    {/if}
  </div>
  <button type="button" class="b-x" on:click={onClose} aria-label="Close"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"/></svg></button>
  <div class="b-side-b" bind:this={rowsEl}>
    {#if loading || error || !rows.length}
      <!-- An unanalysed form shows the word and its place only (R-E1). So does one still loading, after a moment. -->
      <div class="b-sh-row b-sh-form" class:b-sh-wait={loading}>
        <p class="b-sh-l"><b lang="grc">{token.t}</b></p>
        {#if error}<p class="b-err">Lookup failed</p>{:else if place}<p class="b-sh-p">{place}</p>{/if}
      </div>
    {:else if rows.length === 1}
      <div class="b-sh-row">
        <p class="b-sh-l"><b lang="grc">{rows[0].head}</b>{#if rows[0].hom}<small>{rows[0].hom}</small>{/if}{' '}<i>{rows[0].gloss}</i></p>
        <p class="b-sh-p">{#each rows[0].rows as r, n}<span>{r.text}{#if r.dialect}{' '}({r.dialect}){/if}{#if n < rows[0].rows.length - 1}{' '}·{/if}</span>{' '}{/each}</p>
      </div>
    {:else}
      {#each rows as row, i (row.head)}
        <svelte:element
          this={hasEntry(row) ? 'button' : 'div'}
          type={hasEntry(row) ? 'button' : undefined}
          class="b-sh-row"
          aria-expanded={hasEntry(row) ? openRow === i : undefined}
          on:click={() => { if (hasEntry(row)) toggleRow(i); }}
          role={hasEntry(row) ? undefined : 'group'}
        >
          <span class="b-sh-l"><b lang="grc">{row.head}</b>{#if row.hom}<small>{row.hom}</small>{/if}{' '}<i>{row.gloss}</i></span>
          <span class="b-sh-p">{#each row.rows as r, n}<span>{r.text}{#if r.dialect}{' '}({r.dialect}){/if}{#if n < row.rows.length - 1}{' '}·{/if}</span>{' '}{/each}</span>
        </svelte:element>
      {/each}
    {/if}
  </div>
  <div class="b-sh-f" class:b-sh-many={rows.length > 1}>
    {#if !loading && rows.some(hasEntry)}
      <button type="button" class="b-sh-lsj" aria-expanded={openRow >= 0} on:click={() => toggleRow(openRow >= 0 ? openRow : rows.findIndex(hasEntry))}><!-- Both labels hold their place, so that the row beside them never shifts. --><span class:b-sh-off={openRow >= 0}>LSJ entry</span><span class:b-sh-off={openRow < 0}>Hide entry</span></button>
    {/if}
    {#if !loading && rows.length === 1 && rows[0].cards[0].ref}
      <a href={`${base}/lemma/${rows[0].cards[0].ref.slug}/`}>{rows[0].cards[0].ref.count.toLocaleString()} times in Aristotle</a>
    {/if}
    {#if onStep}
      <span class="b-sh-n">
        <button type="button" aria-label="Previous word" on:click={() => onStep?.(-1)}><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M11.5 3.5L6 9l5.5 5.5" stroke="currentColor" stroke-width="1.6" fill="none"/></svg></button>
        <button type="button" aria-label="Next word" on:click={() => onStep?.(1)}><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M6.5 3.5L12 9l-5.5 5.5" stroke="currentColor" stroke-width="1.6" fill="none"/></svg></button>
      </span>
    {/if}
  </div>
</aside>
{:else if b}
<aside
  class="b-side"
  bind:this={dialogEl}
  role="dialog"
  aria-label="Word: {token.t}"
  tabindex="-1"
>
  <div class="b-side-h">
    <p class="b-w" lang="grc">{token.t}</p>
    {#if place}<p class="b-loc">{place}</p>{/if}
    <button type="button" class="b-x" on:click={onClose} aria-label="Close"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"/></svg></button>
  </div>
  <div class="b-side-b">
    <!-- An unanalysed form shows the word and its place only (R-E1). -->
    {#if error}
      <p class="b-err">Lookup failed</p>
    {:else if !loading}
      {#each cards as card (card.id)}
        <section class="b-card">
          <p class="b-lem" lang="grc">{card.head}{#if card.hom}<small lang="en">{card.hom}</small>{/if}</p>
          {#if card.gloss}<p class="b-gls">{card.gloss}</p>{/if}
          {#if card.rows.some((r) => r.text)}
            <ul class="b-prs">{#each card.rows as row}<li>{row.text}{#if row.dialect}{' '}<em>{row.dialect}</em>{/if}</li>{/each}</ul>
          {/if}
          {#if card.ref?.distinctiveness_label}<p class="b-dist">{card.ref.distinctiveness_label}</p>{/if}
          <p class="b-card-f">
            {#if card.lsjKey || !useLocalLexicon}
              <button
                type="button"
                aria-expanded={openId === card.id}
                on:click={(e) => toggleCard(card, (e.currentTarget as HTMLElement)
                  .closest('.b-card')?.querySelector('.grammata-mount') as HTMLElement)}
              >{openId === card.id ? 'Hide' : 'Show'} the LSJ entry</button>
            {/if}
            {#if card.ref}<a href={`${base}/lemma/${card.ref.slug}/`}>{card.ref.count.toLocaleString()} times in Aristotle</a>{/if}
          </p>
          <div class="card-entry" hidden={openId !== card.id}>
            {#if useLocalLexicon}
              {#if card.lsjKey && lsj.find(e => e.key === card.lsjKey)}
                <!-- eslint-disable-next-line svelte/no-at-html-tags -->
                {@html renderLsjEntry(lsj.find(e => e.key === card.lsjKey)!.html, { base })}
              {/if}
            {:else}
              <div class="grammata-mount"></div>
            {/if}
          </div>
        </section>
      {/each}
    {/if}
    {#if onStep}
      <p class="b-keys"><button type="button" on:click={() => onStep?.(-1)}>← Previous word</button><button type="button" on:click={() => onStep?.(1)}>Next word →</button></p>
    {/if}
  </div>
</aside>
{:else}
<div
  class="word-sidebar"
  class:as-sheet={asSheet}
  class:word-rail={rail}
  bind:this={dialogEl}
  transition:fly={reduceMotion || rail ? { duration: 0 } : asSheetHere ? { y: 600, duration: 260, opacity: 1 } : { x: 420, duration: 220, opacity: 1 }}
  role="dialog"
  aria-label="Word analysis"
  tabindex="-1"
>
  <div class="word-sidebar-head">
    <span class="popup-surface" lang="grc">{token.t}</span>
    <button class="settings-close" on:click={onClose} aria-label="Close">{worded ? 'Close' : '×'}</button>
  </div>
  <div class="word-sidebar-body">
    {#if loading}
      <div class="popup-loading">Looking up…</div>
    {:else if error}
      <div class="popup-loading">Error: {error}</div>
    {:else if analyses.length === 0}
      <div class="popup-loading">No analysis found for this form.</div>
    {:else}
      {#each shown.cards as card, i (card.id)}
        {#if i === shown.from}<p class="less-likely">Less likely</p>{/if}
        <div class="analysis-card" class:card-open={openId === card.id} class:card-unlikely={card.unlikely && shown.from >= 0}>
          <button
            type="button"
            class="card-face"
            aria-expanded={openId === card.id}
            on:click={(e) => toggleCard(card, (e.currentTarget as HTMLElement)
              .parentElement?.querySelector('.grammata-mount') as HTMLElement)}
          >
            <!-- &nbsp;, not a plain space: Svelte trims whitespace at the start of an
                 element's content, so " (B)" shipped as "(B)" hard against the headword.
                 It also keeps LSJ's letter from wrapping away from the word it marks. -->
            <span class="lemma" lang="grc">{#if worded}<span class="lemma-from" lang="en">from</span>{' '}{/if}{card.head}{#if card.hom}<span class="lemma-hom" lang="en">&nbsp;({card.hom})</span>{/if}</span>
            <span class="gloss">{card.gloss}</span>
            {#if !card.gloss && card.properName}
              <!-- Morpheus carries no gloss for most names (LSJ has no entry to
                   draw one from), so about a quarter of the corpus's lemmata
                   arrived with this slot blank. Naming the blank is honest;
                   inventing an English rendering of the name would not be. -->
              <span class="gloss gloss-note">proper name</span>
            {/if}
            {#if card.under}
              <span class="gloss gloss-note">LSJ treats it under <span lang="grc">{card.under}</span></span>
            {/if}
            {#if card.pos.length}<span class="card-class">{classLine(card.pos)}</span>{/if}
            <dl class="parse-rows">
              {#each card.rows as row}
                <dt>{worded ? parseInWords(row.text) : row.text}</dt>
                <dd>{row.dialect}</dd>
              {/each}
            </dl>
            <span class="card-open-hint">
              <span class="card-arrow" aria-hidden="true">▸</span>
              {openId === card.id ? 'Hide LSJ definition' : 'Show LSJ definition'}
            </span>
          </button>

          {#if card.ref?.distinctiveness_label}<em class="distinct-label">{card.ref.distinctiveness_label}</em>{/if}
            {#if card.ref}
            <a class="lemma-link" href={`${base}/lemma/${card.ref.slug}/`}>
              Appears {card.ref.count.toLocaleString()}× across Aristotle
              <span class="lemma-link-arr" aria-hidden="true">→</span>
            </a>
          {/if}

          <div class="card-entry" hidden={openId !== card.id}>
            {#if useLocalLexicon}
              {#if card.lsjKey && lsj.find(e => e.key === card.lsjKey)}
                <!-- eslint-disable-next-line svelte/no-at-html-tags — sanitized by renderLsjEntry -->
                {@html renderLsjEntry(lsj.find(e => e.key === card.lsjKey)!.html, { base })}
              {:else}
                <div class="popup-loading">No dictionary entry for this form.</div>
              {/if}
            {:else}
              <div class="grammata-mount"></div>
            {/if}
          </div>
        </div>
      {/each}
    {/if}
  </div>
</div>

{/if}

<!-- No <style> block here on purpose. Reader pages load global.css and nothing
     else, so a component style block ships NOWHERE — it works in `astro dev`,
     which is how .lemma-link went unstyled in production while every local
     check passed. The popup's styles live in global.css under
     "word popup: analysis cards". -->

