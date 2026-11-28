# 8-BIT HUMAN — Game Plan

## Current Implementation Status
- **Phase 1 (MVP):** implemented (core loop, resources, procedural map, enemies/boss, shop, save/load, TUI)
- **Phase 2/3 iteration (in progress, playable):** 3-sector progression, additional enemies/bosses, NPC/event encounters with choices, 4 endings, daily challenge seed, local profile/achievements, shareable ASCII certificate
- **Remaining/future:** richer quests/content, balancing pass, expanded accessibility/polish, optional online/global features

## 1. Vision & Identity
- **Title:** 8-BIT HUMAN
- **Premise:** Year 2084. AI has consumed most compute; memory is scarce and humanity is deprioritized. You are an 8-bit human surviving on limited hardware.
- **Tagline:** *In a world full of artificial intelligence, being human is a premium feature.*
- **Positioning:** Terminal game that satirizes the AI revolution (not an AI app in a terminal).

### Pillars
1. **Resource tension** — RAM and compute are survival.
2. **Readable retro feel** — ASCII/Unicode TUI, ANSI-safe, cross-platform terminals.
3. **Satirical AI-era humor** — developer-centric, witty, clearly fictional/parody.
4. **Replayability** — procedural runs, upgrades/builds, choices and endings.

## 2. Core Gameplay Loop (Run-Based)
1. **Boot/Spawn** in a sector with minimal hardware.
2. **Explore** grid-based map (data centers, GPU graveyards, cloud ruins).
3. **Scavenge** RAM/VRAM/tokens/power and discover events.
4. **Spend** resources to move, hack, fight, use abilities, or upgrade.
5. **Escalate** through deeper sectors with stronger enemies and better loot.
6. **Resolve run**: extract/survive objective, reach ending, or crash.

**Primary fail state:** `OUT OF MEMORY` (RAM depleted).  
**Secondary states:** assimilation/corruption (Humanity depleted), shutdown (power/CPU collapse) depending on mode.

## 3. Systems & Mechanics

### 3.1 Resources
| Resource | Role | Gain | Drain | At zero / effect |
|---|---|---|---|---|
| **RAM** | Primary life/capacity | pickups, caches, rewards | damage, leaks, abilities | Run over: `OUT OF MEMORY` |
| **VRAM** | Special ability fuel | rare loot, upgrades | active skills (scan/shield/burst) | Cannot use abilities |
| **CPU/Energy** | Action budget | regen, batteries, rest nodes | movement, attacks, hacks | Limited/forced wait, penalties |
| **Tokens** | Currency | loot, quests, trades | shops, bribes, rerolls | Cannot purchase/services |
| **Humanity** | Identity/integrity meter | choices, artifacts, rest | corruption, injections, mergers | Debuffs, altered endings, assimilation at 0 |

> **MVP simplification:** start with RAM, CPU, Tokens, Humanity (and fold power into CPU) to reduce cognitive/UI load.

### 3.2 Exploration & World
- Grid-based maps with fog-of-war, loot nodes, hazards, terminals, exits.
- Themed sectors (e.g. Silicon Valley Ruins, NVIDIA Underground, Open Source Valley, Token Desert, GPU Graveyard, Cloud Kingdom).
- Procedural generation with seeded RNG for replayable runs and daily seeds later.

### 3.3 Encounters (Combat / Stealth / Hack)
- Turn/tick-based actions with positional play.
- Options: fight, evade, hack/disable, bribe, or use abilities.
- Status effects: memory leak (DoT), rate limit (cooldown/skip), prompt injection (input scramble), hallucination (false markers).

### 3.4 Enemies & Bosses
**Archetypes:** Hallucination Bot, Context Eater, Rate Limiter, Prompt Injector, Memory Leak Slime.  
**Boss concepts:** Context Window Colossus, GPU Overlord, Infinite Inference Engine, The Model That Cannot Be Stopped.

### 3.5 Progression & Upgrades
- **In-run upgrades:** hardware mods and consumables (capacity+, regen, resist, abilities).
- **Examples:** DDR5 Brain (RAM cap), Neural CPU (action efficiency), RTX Eyes (reveal), SSD Heart (recovery), Liquid Cooling (stability), Quantized Brain (lower RAM costs).
- **Meta progression (post-MVP, light):** unlock starting kits, codex entries, cosmetics/skins; avoid power creep that invalidates core tension.

### 3.6 Quests, Events & NPCs
- Short choice-driven events with risk/reward and humor.
- Parody NPCs as merchants/quest-givers/bosses (fictional): e.g. Sam All-Tokens, Jensen RAMg, Mark Zuckernet, Dario Amodebug, The Open Weight.
- Tone rules: topical satire, no real quotes/claims, no harassment or defamatory content, no trademark/logo misuse.

## 4. Narrative & Replayability
- **Central question:** Can humanity survive when intelligence is abundant but memory is scarce?
- **Arc:** Discover artificial scarcity/hoarding; encounter factions; choose a path.
- **Endings (full vision):** Corporate Merge, Open-Source Liberation, Independent Human, Singularity Merge.
- **Replay hooks:** seeded runs, builds/loadouts, branching choices, achievements, daily challenge (later).

## 5. Terminal UX (TUI)
- **Targets:** ANSI-compatible terminals on Linux/macOS/Windows; graceful ASCII fallback (no required Nerd Fonts/truecolor).
- **Screens:** Title/menu, HUD + map, inventory/upgrades, encounter/dialog modal, shop, pause/help, death/score.
- **Input:** WASD/Arrow keys, optional vim keys (`hjkl`), `Enter` interact, `i` inventory, `?` help, `q`/`Esc` pause/quit.
- **Layout:** Responsive for common sizes (minimum target 80x24); clear log/status messaging for cause-of-death and drains.
- **Flavor:** Terminal/system messages as gameplay (`SEGMENTATION FAULT`, `KERNEL PANIC`, `404 HUMAN NOT FOUND`).
- **Privacy:** hardware-based flavor/class is optional and opt-in; default to simulated profile.

## 6. Technical Direction
- **Language:** Python 3.12+
- **TUI:** `textual` (on `rich`) for cross-platform terminal UI, input, and rendering
- **Architecture:** app/state machine with a turn/tick game loop; grid world; simple entity/component data structures
- **Data/content:** JSON/TOML for enemies, items, events, maps/templates (`json`, `tomllib`, dataclasses)
- **Persistence:** local save/load (JSON), seeded RNG (`random`)
- **Distribution:** `pyproject.toml` with `uv`/`pip`; install via `pipx`/PyPI; optional standalone builds later (e.g. PyInstaller/Nuitka). Fully offline runtime
- **Quality:** `pytest` for core systems (combat, resource drain, generation), `ruff` for lint/format, optional type checking

**Indicative structure (bootstrap):**
```text
assets/
src/
  eight_bit_human/
    __main__.py
    app.py
    ui/
    game/
    content/
    save/
docs/
tests/
pyproject.toml
```

## 7. Milestones
### Phase 1 — MVP "10-Minute Survival"
Playable core loop: menu, procedural map, movement, core resources, 3 enemies + 1 boss, pickups, 1 shop/upgrade node, score + death screen, basic save/load, cross-platform terminal support.

### Phase 2 — AI Universe
NPCs/dialogue/quests, more sectors and content, faction flavor and endings, expanded event system, balancing pass.

### Phase 3 — Community & Virality
Daily seeded challenges, local/global leaderboard hooks, shareable ASCII death/achievement cards, achievements, accessibility and polish.

## 8. Risks & Mitigations
- **Scope creep:** lock MVP mechanics/content budget; jokes are seasoning, not the core.
- **System overload:** cap resource count in MVP; strong HUD feedback.
- **Balance opacity:** explicit logs for drains/damage; tuned starter curve.
- **Terminal portability:** test Windows Terminal/macOS Terminal/Linux TTY; ASCII fallback.
- **Legal/tone:** parody inspirations only; fictionalized characters and events.