# John of St. Thomas, Cursus Philosophicus Thomisticus, from Vetera Novis

Saved 2026-12-07 from Vetera Novis (veteranovis.org), the Schola Thomistica library run by GitHub user julioalonzom. All five volumes the site holds; it has no Cursus Theologicus.

Not in a git repo: `julioalonzom/vetera-novis-diplomatic` holds diplomatic page files for other works but none of John of St. Thomas. These files are the site's own "Download" export, JSON format, which is the reader's text with section tree, titles in each language, and per-source rights.

| File stem (`cursus-philosophicus-thomisticus-…`) | Reiser tomus, as the export names it | Sections | Latin + English | Spanish |
|---|---|---|---|---|
| `prima-pars-artis-logicae` | I (1930) | 112 | 100 text sections | 100 |
| `secunda-pars-artis-logicae` | I (1930) | 141 | 124 | 124 |
| `prima-pars-philosophiae-naturalis` | II (2nd ed., 1948) | 121 | 109 | 108 |
| `secunda-pars-philosophiae-naturalis` | II (2nd ed., 1948) | 104 | 102 | 22 |
| `tertia-pars-philosophiae-naturalis` (De anima) | III (1937) | 72 | 72 | none |

VN's slugs do not follow Reiser's part names. Reiser never published a *Philosophiae Naturalis Secunda Pars*: VN's `secunda-pars-philosophiae-naturalis` is Reiser's *Tertia Pars* (Lyceum's volume II-II), and VN's `tertia-pars-philosophiae-naturalis` is the *Quarta Pars*, De anima (Lyceum's III). Source: the Lyceum Institute's announcement of 2025-08-06.

Sections without text are headings whose text sits in their children. Every section with Latin has English; no section is withheld. The export allows two languages a call, so each volume is two files: `.la-en.json` and `.es.json`.

## Rights

Per the export metadata: the Latin is transcribed from Reiser's Marietti edition (marked public-domain edition; some volumes' Latin carries CC BY 4.0 as Vetera Novis's own transcription); the English and Spanish are Vetera Novis's own contributions under CC BY 4.0, with some corrections and contributed pieces CC0. Credit "Vetera Novis (veteranovis.org)" and the Reiser volume; each section's `sources` names its own attribution. The site's /ai page says the translations are AI-made working translations; one Spanish source says "con asistencia de IA; pendiente de revisión humana".

## Refetch

```sh
curl -o "$slug.la-en.json" "https://api.scholathomistica.com/api/works/$slug/export?format=json&languages=la&languages=en"
```

A 202 reply means the export is being prepared; retry after its `Retry-After`. Other formats: `md`, `txt`, `tei`, `pdf`, `epub`.
