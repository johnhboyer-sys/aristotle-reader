# Handoff: Aristotle's questions (a record of each work, passage by passage)

Trial on the De anima only, 23 December 2026, on `claude/da-questions-trial` (not merged). Everything is in `docs/questions-da/`; start with its README.

## State
- **Parked by the owner, 25 December 2026 ("Park for now").** Nothing is running. Do not take it up again until he says so.
- Done: two independent records of the whole work, one settled list of 149 questions, a check against Aquinas's division, a last hostile check, and the page.
- Page (private): https://claude.ai/artifact/Naj8E4CTD4hTsJbmK7D9Q1 . It asks one thing: is this worth doing for the rest of Aristotle? The answer is saved in its database, document `verdict/answer` (`answer`, `words`, `at`).
- Waiting for that answer. Do not start another work before it.
- No person, and no model but Claude, has checked any of it. Grok or Codex should read `final/questions.json` against the Greek first.

## Decided in this trial, and why
- A passage is one move: the stretch that does one thing on one question.
- Quotations are checked by script, word for word at the line. That catches bad quotations and not bad readings; the last check, by a reader who had not seen the arguments, found 10 faults in 149 entries (2 serious) after two readers and a settling. Keep that step.
- "Never answered" is given freely. When two statuses were possible the lower one was taken.
- Interpreters are named only from pages that were opened (three pages of the Stanford Encyclopedia).
- The records in `readers/` are the raw ones: they were not merged. Only the questions were settled. A tool built on the passages themselves needs that done first.

## Known weak places
- `starting-points` (402a19), `what-belongs-to-soul` (402a7), `the-other-two` (403b9), `affected-without-perceiving` (424b3): see each entry.
- Page length: some entries give six or seven places.
- The live reader, on a phone in the Both view: a link to a line deep inside a very long paragraph (407a10-20 and 411b24 were seen) lands up to two screens off, because the text is laid out again after the jump. `?loc=` links also stop short, since they scroll smoothly. The page uses `#407a17`, which is right in most places. The fault is the site's and was not touched here.
