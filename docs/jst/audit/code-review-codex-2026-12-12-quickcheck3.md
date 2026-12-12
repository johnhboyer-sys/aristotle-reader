## Re-check

1. **Fixed.** Under the write lock, a mark applies only if its `(load, seq)` is newer than the last pair for that row. [Lines 97–103](docs/jst/review/quick_check.py#L97), [126–136](docs/jst/review/quick_check.py#L126)
2. **Fixed.** A no-op advances the row’s sequence without adding history or changing the check. [Lines 126–136](docs/jst/review/quick_check.py#L126)
3. **Fixed.** An unreadable success reply leaves the mark pending. A tap or a return to the visible page can retry it with the same pair. [Lines 378–402](docs/jst/review/quick_check.py#L378), [408–430](docs/jst/review/quick_check.py#L408)
4. **Fixed.** The signature hashes `json.dumps(rows)`. Loading retains the check only if the saved page number and ordered row list match. [Lines 71–86](docs/jst/review/quick_check.py#L71)
5. **Fixed.** The server stores the check’s operation ID, and a matching `/state` reply clears the failure message. [Lines 139–149](docs/jst/review/quick_check.py#L139), [373–376](docs/jst/review/quick_check.py#L373), [419–423](docs/jst/review/quick_check.py#L419), [552–553](docs/jst/review/quick_check.py#L552)

## New defects

- **A later wrong tap can disappear in an older tab.** Open two tabs. In the newer tab, flag and clear a row. Then flag it in the older tab. The server rejects that later tap’s sequence because the tab loaded earlier, returns 200, and the client drops the pending flag. [Lines 126–136](docs/jst/review/quick_check.py#L126), [349–353](docs/jst/review/quick_check.py#L349), [391–399](docs/jst/review/quick_check.py#L391), [573–575](docs/jst/review/quick_check.py#L573)
- **Clearing a wrong mark after a check makes the row count as right.** Check the page with a row marked wrong, then clear the mark. The UI warns that a mark changed, but `verdicts()` uses the old check and the current marks, so the row counts as right without a fresh press. [Lines 130–157](docs/jst/review/quick_check.py#L130), [367–371](docs/jst/review/quick_check.py#L367)
- **Moving to the next page can discard an unsent wrong mark.** While one save is slow, flag a second row and follow the next-page link. The second flag exists only in the departing page’s pending map. If the browser unloads the page before the first save finishes, it never sends the second flag. [Lines 349–353](docs/jst/review/quick_check.py#L349), [391–414](docs/jst/review/quick_check.py#L391), [462–472](docs/jst/review/quick_check.py#L462)
- **A temporary queue omission can erase a saved wrong mark.** Serve a rebuilt queue that omits a flagged row, then save any change to the same rulings file. The write saves only marks for rows in that queue. When the row returns, its flag is gone. [Lines 77–86](docs/jst/review/quick_check.py#L77), [97–109](docs/jst/review/quick_check.py#L97)
- **A row can count as right before its scan appears.** The browser loads scan images lazily, and Checked can run while an image is pending or has failed. The server checks only the submitted marks, so an unmarked row can count as right even though John never saw its scan. [Lines 139–157](docs/jst/review/quick_check.py#L139), [356–363](docs/jst/review/quick_check.py#L356), [419–423](docs/jst/review/quick_check.py#L419), [441–445](docs/jst/review/quick_check.py#L441)
- **One held key can undo a wrong mark.** Holding Enter or Space on a row triggers repeated `keydown` events. Each event toggles the mark, so one press can flag the row and then clear it. [Lines 408–417](docs/jst/review/quick_check.py#L408)

Codex session ID: 01a26c01-4ab1-78b1-afc7-da8a337f5c86
Resume in Codex: codex resume 01a26c01-4ab1-78b1-afc7-da8a337f5c86
