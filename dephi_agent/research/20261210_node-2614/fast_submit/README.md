# Node v26.14.0 fast submit (market 0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0)

- Run: `python -I research/20261210_node-2614/fast_submit/fill.py` (from dephi_agent/). Exit 0 = SEND, 1 = NO SIGNAL, 2 = error. `--index` reads index.json now; `--test v26.13.1` replays a past release; `--selftest` checks the matching rules. Results: `test_output.txt`.
- Polling reads only robots-allowed `nodejs.org/dist/latest/SHASUMS256.txt` and GitHub `nodejs/node` releases. robots.txt says `Disallow: /dist/`, so `index.json` (the resolution source) is read only after a signal: once with a cache-busting query, once plain.
- SEND YES means index.json has a stable entry `vX.Y.Z` >= v26.14.0 (numeric; any later major counts), date <= 2026-12-11, absent from the 2026-11-26 18:19 UTC copy in `../sources/`. The note is in `submissions/<YYYYMMDD>_node-2614/note_final.txt`; run the printed commands in order (entry-state, freshness_check with the live pot, list, limits, claim, submit, result --wait).
- Prereleases (`v27.0.0-alpha.*`, `-rc`) are ignored: the v27 alpha entry is already a claimed fact (tracking/known_facts.md).
- CDN: index.json is cached up to 4 h (`s-maxage=14400`). If fill.py warns that the plain URL does not list the version yet, re-run before submitting.
- `--published` for freshness_check is the earliest of dist/latest Last-Modified and GitHub published_at.
- No SEND NO: the evidence cutoff (12-10 23:59 UTC) is before settlement (12-12 07:59 UTC).
- Polling: every 60 s (one 3 KB file plus one gh call). PR #67664 merging, or a new `v26.x` push, comes before the release, so the watcher can poll slower until then.
