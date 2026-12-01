# 8-BIT HUMAN

*The last human resource is running out.*

**Tagline:** In a world full of artificial intelligence, being human is a premium feature.

`8-bit-human` is an open-source, retro-style terminal survival roguelike set in an AI-dominated dystopia where **RAM is the most valuable resource**. Explore abandoned compute facilities, fight parody AI agents, manage scarce resources, upgrade your hardware, and survive the memory apocalypse — all from your terminal.

![screen shot of actual game](https://private-user-images.githubusercontent.com/96447724/724854343-0921678a-c927-4a27-b8a9-8b725c8ddaaf.png?jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3OTYxMjEyNzIsIm5iZiI6MTc5NjEyMDk3MiwicGF0aCI6Ii85NjQ0NzcyNC83MjQ4NTQzNDMtMDkyMTY3OGEtYzkyNy00YTI3LWI4YTktOGI3MjVjOGRkYWFmLnBuZz9YLUFtei1BbGdvcml0aG09QVdTNC1ITUFDLVNIQTI1NiZYLUFtei1DcmVkZW50aWFsPUFLSUFWQ09EWUxTQTUzUFFLNFpBJTJGMjAyNjEyMDElMkZ1cy1lYXN0LTElMkZzMyUyRmF3czRfcmVxdWVzdCZYLUFtei1EYXRlPTIwMjYxMjAxVDEwMjkzMlomWC1BbXotRXhwaXJlcz0zMDAmWC1BbXotU2lnbmF0dXJlPTcxOWFhMGY1NjgzNWM1YTRjMjBkNzllNjdhMGRmM2RlMzUxY2ZhMzFiNjkzZjk3N2Q1NmQ2MThiNDM0YjcxZTImWC1BbXotU2lnbmVkSGVhZGVycz1ob3N0JnJlc3BvbnNlLWNvbnRlbnQtdHlwZT1pbWFnZSUyRnBuZyJ9.2Ei31uiSv5mxdQ2spmaaoWtsd2RumIjVu-6yT1m7EYA)

## Concept
- **Genre:** Survival roguelike (TUI)
- **Platform:** Linux, macOS, Windows (ANSI-compatible terminals)
- **Core loop:** Explore → Scavenge RAM/resources → Survive encounters → Upgrade → Defeat boss → Extract
- **Lose conditions:** `OUT OF MEMORY` (RAM 0) or `HUMANITY LOST` (Humanity 0)

## Install

```bash
# pip
pip install 8-bit-human

# pipx (isolated CLI install)
pipx install 8-bit-human

# uv
uv tool install 8-bit-human
```

Run:

```bash
8-bit-human
# or
python -m eight_bit_human
```

## Stack
- **Language:** Python 3.12+
- **TUI:** [Textual](https://textual.textualize.io/) + Rich
- **Distribution:** PyPI (`pip` / `pipx` / `uv`)

## Development Setup
```bash
git clone https://github.com/yuvraj0028/8_bit_human.git
cd 8_bit_human
uv venv .venv
uv pip install -e ".[dev]" -p .venv/bin/python

# run from source
.venv/bin/8-bit-human
# or
.venv/bin/python -m eight_bit_human
```

## Controls
- Move: Arrow keys / WASD / `hjkl`
- Wait (recover CPU): `.` or Space
- Interact / Shop / Event / Ending choice: `e` or Enter
- **Inspect map:** `x` (move cursor to examine any tile; `x` or `Esc` to exit inspect mode)
- Scan (if unlocked): `v`
- Save: `Ctrl+S` (autosaves on menu; finished runs clear save)
- Help: `?`
- Menu from game: `q` or `Esc` (exits inspect mode first)

## Features (Current Iteration)
- **3-sector run progression:** GPU Graveyard → Token Desert → Cloud Kingdom (stats/upgrades carry over)
- **Core resources:** RAM, CPU, Tokens, Humanity
- **Enemies:** Leak Slime, Rate Limiter, Prompt Injector, Hallucination Bot, Memory Leak Monster
- **Bosses:** Context Window Colossus, GPU Overlord, The Model That Cannot Be Stopped (boss spawns on EX; EX is hidden/locked until boss is defeated)
- **NPC parody encounters:** choice-driven events (Sam All-Tokens, Open Weight collective, Jensen RAMg)
- **Endings (final sector):** Independent Human, Open-Source Liberation, Corporate Merge, Singularity Merge
- **Daily challenge:** deterministic daily seed with tuned starting resources
- **Meta:** local profile/achievements, run stats, shareable ASCII death/victory certificate
- **Systems:** procedural 55x33 fixed (non-scrollable) maps with large letter-based tile icons, consolidated HUD/INFO panel layout + inspect mode, pickups, shop/upgrades, scan, score/turn tracking, save/load (`~/.8_bit_human/savegame.json`), profile (`~/.8_bit_human/profile.json`)

## Development
```bash
# run checks from project venv
.venv/bin/python -m compileall src tests
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check src tests
.venv/bin/python -m ruff format --check src tests
```

## Design Pillars
1. **Resource tension** — every action has a compute cost
2. **Retro terminal feel** — readable ASCII/Unicode with graceful fallbacks
3. **Satirical AI-era humor** — witty, developer-centric parody
4. **Replayability** — procedural runs, builds, and meaningful choices

## License
[MIT](LICENSE)
