# Fast submit: Article 49.3 on the PLFSS 2027 (0x10f7f232…)

- Run: `python -I fill.py` makes 1 request to the AN dossier PLFSS_2027 (robots Crawl-delay 30, so leave at least 30 s between runs and other AN fetches). Tests: `--test` (PLFSS 2025, Barnier 49.3 of 2024-12-02, gives SEND YES) and `--test-no` (PLFSS 2026, new reading voted 2025-12-09, gives SEND NO). Results are in `test_output.txt`.
- `SEND YES`: the dossier lists "Engagement de responsabilité du Gouvernement (Art.49.3)" with a Paris date from 28 Nov to 11 Dec 2026. `--published` uses the "Mise en ligne" time converted to UTC.
- `SEND NO [NEAR-DECISIVE]`: the new reading was adopted by vote with no 49.3 and no lecture définitive dated on or before 11 Dec. 49.3 is still legally possible later, and notes.md R4 scored this 7.65, so send only with a review PASS.
- `CHECK BY HAND`: an entry is dated 12 Dec in Paris. It counts only if it came before 00:59 Paris.
- The No based on the agenda (new reading set after 11 Dec) is `../monitor.py` SIGNAL=SEND_NO_R1A1.
- Lag: the dossier entry appears with the "Mise en ligne" of the text, 1-24 h after the sitting, while the news reports it at once. A Yes note from this record risks a duplicate (notes.md R3). Run freshness_check first.
- Polling: every 60 min now; every 5 min (with ≥ 30 s between AN requests) while the new reading is in plenary (expected from 12-07) until the cutoff, 2026-12-10 23:59 UTC.
