# Fast submit: DISCUSS on draft-ietf-mpls-mna-ioam (0xda5d046f…)

- Run: `python -I fill.py` (live). Test: `python -I fill.py --test` (past Discuss on draft-ietf-mpls-mna-ps-hdr, 2026-07-30); output in `test_output.txt`.
- Reads the Datatracker ballot-position API (public, robots.txt allows /api). Counts only formal `pos=discuss` events strictly after 2026-11-24T09:08:32.526Z and at or before 2026-12-03T20:00:00Z (criteria say 20:00, title says 23:59: criteria win).
- `SEND YES`: a formal Discuss is in the window. The note is written to `submissions/<YYYYMMDD>_ietf-mna-ioam/note_final.txt` and the exact commands are printed. Run them in order: entry-state, freshness_check (put the live pot in), list, limits, claim, submit, result. Stop if freshness says STALE.
- `NO SIGNAL`: nothing decisive; the line shows the current positions. No-direction facts are handled by `../check_cutoff.py`, not here.
- Evidence cutoff 2026-12-02 12:00 UTC; the script refuses after it.
- Polling: every 10 min now; every 2 min from 2026-12-01 14:00 UTC to the cutoff (ADs usually ballot in the 48 h before the 12-03 telechat).
- The script never submits and never reads `.env`.
