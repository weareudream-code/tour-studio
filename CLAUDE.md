# Tour Studio (Udreament)

## Codebase Navigation
**Always read `CODEBASE_INDEX.md` before opening any source file.**
It contains the complete file map with exports and purpose for every file.
Use it to locate the exact file you need, then read only that file.


Udreament sells virtually staged 360° tours, staged photos and walkthrough videos to real estate agents and Airbnb hosts in Los Angeles. This folder is the whole production system.

- **Studio app:** `python3 studio/server.py` → http://localhost:8787. Agents (name, company, contact) are JSON in `db/agents/`, houses in `db/projects/` with an `agentId`, uploads and results in `media/`. The page refreshes every 2 seconds, so files you write appear on their own.
- **Python:** run `kit/` scripts with `.venv/bin/python` (made by `setup_mac.sh`); Homebrew's `python3` has none of the packages. The studio server needs only `python3`.
- **Toolkit:** `kit/` (Blender scene builder, renderer, 360 tools, free sharpener, video maker, page templates, QA script).
- **Work folders:** `houses/<house id>/` holds renders, cube faces and other intermediate files. Never put them in `media/` unless they are a result to show.
- **The procedure** is the `house-tour-builder` skill in `.claude/skills/`. Use it whenever the user says "Run Tour Studio for …", drops listing files, or asks for a tour, staging, sharpening or a video.

Rules:
- **Ask before spending paid AI credits** (Higgsfield, Kling). Say the estimate first. Sharpening and the photo video are free and need no approval.
- **Label every staged image and tour "Virtually staged".**
- **Keep the user's own wording** in notes and pitches plain and short. He reads quickly, so lead with the result.
- **Only use or control his computer's apps (computer use) when he explicitly asks.** Working on files in this folder is fine.
