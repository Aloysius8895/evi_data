# Restoring this project in a new environment

This repo backs up only what we wrote ourselves (CLAUDE.md, `.claude/agents/`, the scripts in `dephi_agent/`, research notes, drafts, tracking data, `report/`). The items below were not uploaded and must be reinstalled in a new environment.

## 1. Cloned repos (put them back in their original locations)

| Location | Source |
|---|---|
| `dephi_agent/gensyn-delphi-skills/` | https://github.com/gensyn-ai/gensyn-delphi-skills.git , then run `npm install` inside it |
| `skills/general/skills/` | https://github.com/mattpocock/skills.git |
| `skills/Copy/scrap/Scrapling/` | https://github.com/D4Vinci/Scrapling.git |
| `skills/Copy/scrap/Agent-Reach/` | https://github.com/Panniantong/Agent-Reach.git |
| `skills/Copy/scrap/browser-use/` | https://github.com/browser-use/browser-use.git |
| `skills/Copy/scrap/crawl4ai/` | https://github.com/unclecode/crawl4ai.git |
| `skills/Copy/rea/` | https://github.com/morluto/rea.git |

The other folders under `skills/` (`general/CLI-Anything`, `data/`, etc.) were placed there separately by the user; copy them back as needed.

## 2. Keys

Create `.env` yourself in `dephi_agent/gensyn-delphi-skills/` (format in step 4 of `dephi_agent/README.md`). **The API key never goes into the repo.**

## 3. Python environment

Create `.venv` under `dephi_agent/` with uv and install Scrapling (recorded in `dephi_agent/README.md`). Some scripts (PDF parsing for PNOG, France 49.3, Japan GDP) need a Python that has pypdf (on this machine that is anaconda).

## 4. Scheduled tasks and background monitors

Cron jobs and background loops live only inside one Claude session. When a new session starts work, restart them following the "Automated runs" table in `dephi_agent/README.md` and `dephi_agent/tracking/README.md`. **Do not run two Claude sessions on the same Delphi account at the same time: they share the submission quota and may submit duplicates.**
