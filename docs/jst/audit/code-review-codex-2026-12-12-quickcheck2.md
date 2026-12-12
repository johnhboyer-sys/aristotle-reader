## Earlier findings

1. **Partly fixed.** A rebuild from `[A, B]` to `[A, C]` now drops `checked_at` and keeps any mark on `A`. For signed saves, `load()` trusts the signature alone. Queue validation accepts any string ID, so an ID containing a newline can give two different row lists the same hash input. Compare the saved row list directly or hash an unambiguous encoding. Lines 71–85, 140–145, 469–473.

2. **Partly fixed.** Both writes reject a stale tab when the replacement server has a different row signature. The signature omits the page number and the rendered content, so a rebuilt queue with the same IDs can still accept a write from the old tab. Two servers sharing a rulings file can also each accept writes for their own queue because they compare against their local rows before taking the lock. Bind writes to the page and queue revision, and verify the active revision under the shared lock. Lines 71–73, 92–107, 115–137, 380, 405.

3. **Fixed within the agreed scope.** `POST /checked` with `text/plain` and `{}` returns 415. The server requires an exact write route, JSON content type, and the expected fields and types. Lines 482–491, 541–555.

4. **Fixed for the original reply-order bug.** The client overlays pending intent on saved marks, sends one mark request at a time, and ignores snapshots with older revisions. A timed-out request can still finish late, as described below. Lines 338–349, 359–385, 391–397.

5. **Partly fixed.** The button blocks while a tap is pending or failed, and the server compares the submitted marks with the saved marks under the lock. Resume can still miss the retry. If the page becomes visible while the request is busy and the refresh finishes before the request fails, nothing retries it when it later fails. A back/forward cache restore only refreshes. Retries also lack a stable request ID. Lines 96–100, 128–137, 346–349, 374–390, 402–416.

6. **Fixed.** The server derives allowed IDs from top-level entries, rejects duplicates and any mismatch with `q["rows"]`, and excludes break partners that lack their own top-level entry. Lines 119–120, 462–479, 502–508.

7. **Fixed.** The update opens the lock with `O_NOFOLLOW`, checks that it is a regular file, and uses a fresh, exclusively created temp file in the rulings directory. Lines 88–107.

8. **Fixed.** Queue validation requires integer counters and positive integer crop dimensions for both main rows and partners. Rendering also converts those values to integers and escapes both sets of Latin text. Lines 424–437, 445–446, 462–479.

## New defects

- **A timed-out mark can overwrite a later tap.** Tap `A` to flag it. Let the server receive the request but delay it before taking the write lock until after the browser times out. Tap `A` to retry, let the retry save, then tap `A` again to clear it. If the original request now takes the lock, it restores the flag. The revision increases at commit time, so the late write looks newer. Keep the same operation ID on retry and deduplicate it under the write lock. Lines 96–107, 115–125, 363–385, 391–397.
- **An interrupted success response can force a reload.** Tap `A`, then tap `B` while `A` is pending. If `A` saves and the browser receives the HTTP 200 headers but times out reading the JSON body, `call()` returns `{}`. `apply()` treats the missing signature as a queue change, and `pump()` removes `A` from the pending map and stops with `B` still queued. Treat an unreadable or invalid success response as an unacknowledged write and keep the pending intent. Lines 359–385.
- **The UI can say a check failed after reading it back from disk.** Press **Checked this page**, let the server commit it, and lose the reply before the browser receives the headers. The error handler sets “Not saved. Press again.” and refreshes. Even if `/state` returns the new check, `show()` gives the error note priority. Give the check a stable operation ID and clear the error when `/state` confirms that operation. Lines 135–137, 350–357, 387–390, 402–407.
- **Two taps that cancel out can create a false “a mark changed since” warning.** After checking the page, tap `A` to flag it and pause its response. Tap an unmarked `B` twice before `A` finishes. The pending map keeps only `B: false`. The server then records a mark event for clearing an already clear row. Even if the actual change to `A` is already accounted for by a check from another tab before `B` saves, the no-op on `B` still triggers the warning. Acknowledge unchanged marks without appending a mark event. Lines 121–125, 354–357, 374–382, 391–397.

Codex session ID: 01a26bfb-c4c8-71f3-90d4-6b1aeb8b08af
Resume in Codex: codex resume 01a26bfb-c4c8-71f3-90d4-6b1aeb8b08af
