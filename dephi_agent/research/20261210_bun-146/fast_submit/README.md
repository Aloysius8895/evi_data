# bun 1.4.6 fast submit (market 0x921e39354e4bfc18251ad1b1c80eec1a3940ab82)

- Run: `python -I research/20261210_bun-146/fast_submit/fill.py` (from dephi_agent/). Exit 0 = SEND, 1 = NO SIGNAL, 2 = error.
- `--test bun-v1.4.5` replays a past release with the threshold set to that tag (window moved around it); `--selftest` checks the matching rules. Results: `test_output.txt`.
- SEND YES means the GitHub releases API (via gh) has a non-draft release tagged `bun-vX.Y.Z` with X.Y.Z >= 1.4.6 (numeric) and `published_at` in (2026-11-28T00:00:00Z, 2026-12-11T00:00:00Z]. The note is already written to `submissions/<YYYYMMDD>_bun-146/note_final.txt`; run the printed commands in order (entry-state, freshness_check with the live pot, list, limits, claim, submit, result --wait).
- Prereleases are not excluded by the criteria; fill.py prints a WARNING if the hit has `prerelease: true`. Tags like `bun-v1.4.6-canary.1` or `canary` do not match the bun-vX.Y.Z form.
- No SEND NO: the evidence cutoff (12-10 00:00 UTC) is before the window end.
- Polling: every 60 s (gh is authenticated, 5,000 calls/h; one call per run). Past pattern: branch `release/bun-vX.Y.Z` created about 5.5 h before the release, so `scripts/watch_b_releases.py` can poll that slower and switch to 60 s once the branch appears.
