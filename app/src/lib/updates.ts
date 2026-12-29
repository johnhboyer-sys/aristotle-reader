// The posts on /updates/ (../data/updates.json, newest first). A body is plain
// text: a line starting with "- " is a bullet, *stars* are italics, **two** are
// bold, and a line that is all bold is a small heading. [words](/path) is a
// link (its address may hold brackets in pairs, as Wikipedia's do), and a line ![caption](/updates/name.png) is a picture in
// public/updates. Everything else is printed as typed.
import posts from '../data/updates.json';

export interface Update { date: string; title: string; body: string }

export const updates = posts as Update[];

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export function inlineHtml(text: string, base = ''): string {
  return esc(text)
    .replace(/\[([^\]]+)\]\(((?:\/|https:\/\/(?=[^)\s]))(?:\([^()\s]*\)|[^)\s])*)\)/g, (_m, words, url) =>
      `<a href="${(url.startsWith('/') ? base + url : url).replaceAll('*', '%2A')}">${words}</a>`)
    .replace(/\*\*(.+?)\*\*(?!\*)/g, '<strong>$1</strong>')
    .replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
}

export const plainTitle = (title: string) => title.replace(/\*/g, '');

/** The home page's line for the newest post, or null where there is none. */
export const newsLine = ([newest]: Update[], base = '') => newest
  ? { href: `${base}/updates/#${newest.date}`, text: `Updated ${shortDate(newest.date)}: ${plainTitle(newest.title)}` } : null;

const HEADING = /^\*\*((?:(?!\*\*).)+)\*\*$/;
const PICTURE = /^!\[(.*)\]\((\/updates\/[\w-]+\.png)\)$/;
export const pictures = (body: string) => body.split('\n').flatMap(l => l.trim().match(PICTURE)?.[2] ?? []);

export function bodyHtml(body: string, base = '', size?: (path: string) => [number, number]): string {
  let html = '', list = false;
  for (const raw of body.split('\n')) {
    const line = raw.trim();
    const bullet = line.startsWith('- ');
    if (list && !bullet) { html += '</ul>'; list = false; }
    if (!line) continue;
    const picture = line.match(PICTURE);
    if (picture) {
      const src = base + picture[2], wh = size?.(picture[2]);
      html += `<figure><a href="${src}" aria-label="Open the picture full size"><img src="${src}" alt="Screenshot; the caption below describes it"${wh ? ` width="${wh[0]}" height="${wh[1]}"` : ''} /></a><figcaption>${inlineHtml(picture[1], base)}</figcaption></figure>`;
      continue;
    }
    const heading = line.match(HEADING);
    if (heading) { html += `<h3>${inlineHtml(heading[1], base)}</h3>`; continue; }
    if (bullet) {
      if (!list) { html += '<ul>'; list = true; }
      html += `<li>${inlineHtml(line.slice(2), base)}</li>`;
    } else html += `<p>${inlineHtml(line, base)}</p>`;
  }
  return html + (list ? '</ul>' : '');
}

const day = (date: string, options: Intl.DateTimeFormatOptions) =>
  new Date(`${date}T12:00:00Z`).toLocaleDateString('en-US', { timeZone: 'UTC', ...options });
export const longDate = (date: string) => day(date, { month: 'long', day: 'numeric', year: 'numeric' });
export const shortDate = (date: string) => day(date, { month: 'long', day: 'numeric' });
