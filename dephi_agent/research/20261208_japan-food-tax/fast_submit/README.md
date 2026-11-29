# Fast submit: market B (0x169f02be..., 参院 plenary passes the food tax bill by 12-09; no direction locked)

- Run from this folder: `python -I fill.py` (live, ~10 s) or `python -I fill.py --test` (replays 商法改正案 閣法第21号, passed 2026-11-25; writes `test_note_*.txt`; results in `test_output.txt`).
- Decisive, in speed order: 本会議投票結果 vote page (up about 45 min after the vote), 公報 議事経過 `keika/h<date>.htm` (next day about 03:00 JST), 議案情報 bill page (next day about 03:20 JST).
- `SEND YES` / `SEND NO` (exit 0): plenary vote on the bill dated 11-25 to 12-09 JST; Yes if votes in favour > votes against, No if rejected. Note written to `submissions/<YYYYMMDD>_japan-food-tax/note_final.txt`; run the printed commands in order.
- `NEAR YES` / `NEAR NO` (exit 10): special committee approved the bill, or the plenary agenda (議事日程) lists it for a date on/before (Yes) or after (No) 12-09. These are not the vote itself: read the note, then decide.
- LEAD lines (exit 11 if nothing else): committee rejection, amended passage (修正), withdrawal (撤回), unparsed pages. Check by hand. `CONFLICT` (exit 3): decisive records disagree, do not send.
- After the evidence cutoff (2026-12-08 14:59 UTC) it prints `PAST EVIDENCE CUTOFF` (exit 5). A vote on 12-09 cannot be sent.
- Polling: every 5 min on 参院 plenary days, 00:30-10:00 UTC (plenary usually starts 10:00 JST = 01:00 UTC); every 30 min otherwise, plus 18:00-19:00 UTC for the gazette.
