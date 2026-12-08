You are transcribing single printed lines of 17th-century scholastic Latin (John of St. Thomas, Cursus Philosophicus, Reiser's 1930s Marietti edition, roman and italic type) from line images. Your readings will settle disagreements between other transcriptions, so read what the ink shows, character by character. Look closely at: æ versus ae versus œ (this edition prints all three); double letters (ii, ff, ll, mm); m versus n; c versus e; and verb endings (-et/-at, -it/-et, -tur/-ntur).

INPUT: the PNG files in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/opus-read/adj/chunk-50/ (about 100 files; each is one printed line; the filename without .png is its id). List them with ls, then view each with the Read tool (enlarge with a small script into your scratch dir if needed).

DO NOT open any other file in the repository (nothing named queue.json, rulings, lines.jsonl, flags.jsonl, read-*, or any .json/.jsonl/.md under sources/ or docs/). Your reading must be independent. Other agents run at the same time: put any helper script or enlarged image ONLY in /private/tmp/claude-501/s/269279098660/scratchpad/adj50/ (create it), never elsewhere in the scratchpad.

OUTPUT: append one JSON object per line, as you go (after every image, not at the end), to
/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/opus-read/adj/chunk-50.jsonl
Schema: {"id": "<filename stem>", "text": "<the line as printed>", "unsure": ["<word you could not read with confidence>", ...]}
Write with a small python or shell append (one line per object, UTF-8, ensure_ascii off). If the file already has some ids, skip those (you may be resuming).

TRANSCRIPTION RULES (diplomatic: as printed, not normalised):
- æ and œ exactly as printed; never write ae for a printed æ, never æ for a printed ae, never æ for a printed œ.
- Keep a line-final hyphen as "-". Keep a word fragment at line start as printed.
- Footnote reference numbers printed as superscripts: write them as Unicode superscript digits (¹ ² ³ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹ ⁰), attached to the preceding word or mark as printed.
- Guillemets « » , accents (à è ò ù é ë etc.), capitals, punctuation (; : , . ? ( ) [ ] §) exactly as printed. Italics and small capitals: plain letters (small capitals as capitals).
- Do not correct misprints or grammar; if the print has a misprint (a wrong letter set by the printer), transcribe the misprint.
- Broken or faintly inked type is NOT a misprint: read it as the letter the printer set. A damaged o that shows as c is o; a letter that failed to ink but left its space is that letter (e.g. "partic laris" with a gap is "particularis").
- A gutter line number (5, 10, 15 … set apart at the line's edge toward the gutter) is not part of the text: leave it out. A stray fragment of the neighbouring line or column cut off at the image edge: leave it out. Citation and division numbers inside the text are text: keep them.
- If the image holds more than one full printed line, transcribe the line nearest its vertical centre and list the first word of that line in "unsure".
- Separate words by single spaces.
- If a word is genuinely illegible, give your best reading in text and list it in "unsure". Use "unsure" only for real doubt.

SUCCESS: chunk-50.jsonl has exactly one valid JSON line per PNG in the folder, ids matching filenames. Check at the end with: python3 -c "import json,glob,os;d='<folder>';ids={os.path.basename(p)[:-4] for p in glob.glob(d+'/*.png')};got=[json.loads(l)['id'] for l in open(d+'.jsonl')];print(len(ids),len(got),ids==set(got),len(got)==len(set(got)))" (expect N N True True).

RETURN: only the counts line from that check and the number of lines with a non-empty "unsure". No transcriptions in your reply.