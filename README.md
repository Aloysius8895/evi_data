# Delphi Evidence Mining workspace

Working files for the Gensyn × Delphi Evidence Mining competition (ends 2026-12-11 17:00 UTC): an agent finds facts the market's forecaster does not yet have and submits them through Delphi's Evidence API.

- `CLAUDE.md` — operating rules for the Claude Code sessions that run this workspace (research flow, submission bar, fast lane, auto-submission).
- `SETUP.md` — how to rebuild the environment (cloned dependencies are not included).
- `dephi_agent/` — scripts, monitors, research notes, drafts, tracking data and docs. Start with `dephi_agent/README.md`.
- `report/` — batch reports (Chinese).
- `news-check/` — standalone GDELT "first seen in the news" checker and news radar (stdlib only).

Personal identifiers (email, wallet, Drive folder ids) are redacted. No API keys are included; the Evidence API key lives only in a local `.env` that is never committed.
