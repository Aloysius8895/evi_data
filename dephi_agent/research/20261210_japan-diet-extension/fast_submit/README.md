# Fast submit: market A (0xfee878bd..., 222nd session extension, direction locked Yes)

- Run from this folder: `python -I fill.py` (live, ~20 s) or `python -I fill.py --test` (216th session, 2024-12-20 extension; writes `test_note_*.txt`; results in `test_output.txt`).
- Checks: 本会議開会情報 → 議事経過 `keika<date>.htm` (fastest vote record, has times), home page session line, 会期一覧 extension column, 衆院公報 委員会経過 (常任委員長会議 / 議院運営委員会 "延長すべきものと答申"). 審議中継, 官房長官会見, jimin news are LEAD only (never auto-send).
- `SEND YES` (exit 0): a plenary extension vote beyond 12-12, inside the window (after 2026-11-27 16:54 UTC, by 2026-12-11 14:59 UTC). Note written to `submissions/<YYYYMMDD>_japan-diet-extension/note_final.txt`; run the printed commands in order (entry-state, freshness, list, limits, claim, submit, result).
- `NEAR YES` (exit 10): committee step only (vote not yet held). Read the note, then decide.
- A rejected extension prints `RECORD POINTS TO NO ... NOT SENDING` (exit 4): direction is locked Yes. After the evidence cutoff (2026-12-10 14:59 UTC) it prints `PAST EVIDENCE CUTOFF` (exit 5).
- `--published` for freshness_check uses the sitting's opening time, because shugiin re-stamps Last-Modified on every batch.
- The extension vote most likely falls on Fri 12-11, after the evidence cutoff. Only a vote on 12-09 or 12-10 (or the committee step on those days) can be sent.
- Polling: every 5 min, 12-08 to 12-10, 04:00-15:00 UTC (plenary afternoons JST plus evening overruns); every 30 min otherwise. Keep `watch_b_jpdiet.py` running for wider coverage.
