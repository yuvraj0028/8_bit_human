# 8-BIT HUMAN — MVP Spec ("10-Minute Survival")

**Goal:** deliver a fun, replayable, fully-offline terminal run in ~10 minutes that proves the core loop before expanding lore/content.

> **Note:** The original MVP scope below has been implemented and expanded with additional iteration features (multi-sector progression, more content, events/endings, daily/profile/certificates). See `README.md` and `docs/GAME_PLAN.md` for current state.

## 1. Scope (Locked for MVP)

### In
- Main menu: New Run, Continue (if save exists), Help/Controls, Quit
- One playable human character on a procedural grid map
- 1 sector theme (e.g. "GPU Graveyard") with multiple generated floors/rooms or a single 20x20 map per run (implementation choice)
- Core resources: **RAM, CPU, Tokens, Humanity**
- Movement, interaction, basic turn/tick loop
- 3 enemy types + 1 boss
- Pickups/loot nodes and hazards
- 1 upgrade/shop node with limited inventory
- Combat/encounter resolution (fight/evade/use item or ability as scoped)
- Score tracking and death/victory screen
- Basic save/load (suspend & resume current run)
- Cross-platform terminal support with ASCII fallback

### Out (Post-MVP)
- Multiple endings/factions, deep quest chains, many NPC dialogues
- Daily challenges, online/global leaderboards, sharing integrations
- Meta-progression trees/unlocks
- Real hardware detection by default (optional later, opt-in)
- Large content roster (many sectors/bosses/items)

## 2. Core Rules & Resources

| Resource | Start (default) | Purpose | Notes |
|---|---:|---|---|
| **RAM** | 16 (units) | Primary life/resource | 0 => `OUT OF MEMORY` (game over) |
| **CPU** | 10 / turn (or max pool) | Action budget | Spent by actions; regen per turn/tick |
| **Tokens** | 0 | Currency | Buy upgrades/items at shop |
| **Humanity** | 100% | Integrity meter | 0 => assimilation/corruption game over (MVP variant) |

- **Actions cost** CPU; many hazards/enemy effects reduce RAM or Humanity.
- **Healing/restore** via pickups or shop items (limited).
- **Win condition (MVP):** defeat sector boss and/or reach extraction node.
- **Lose conditions:** RAM <= 0 or Humanity <= 0.

## 3. Map & Content Budget
- **Map:** procedural 20x20 (or equivalent playable area) with walls, floor, loot, enemies, shop, exit/boss trigger.
- **Player:** 1 start spawn.
- **Enemies (3 types):**
  1. **Leak Slime** — low damage, applies RAM drain over time
  2. **Rate Limiter** — reduces/skips player action efficiency (CPU pressure)
  3. **Prompt Injector** — occasional control/input disruption or debuff (Humanity/RAM pressure)
- **Boss (1):** **Context Window Colossus** — higher HP, multi-hit/drain pattern, guards objective.
- **Pickups:** RAM cell, CPU battery, Token cache, Humanity patch (names/flavor TBD).
- **Upgrades/Items (5 total in pool/shop), examples:**
  - +RAM capacity / restore
  - CPU efficiency or max CPU
  - Leak resistance
  - Reveal/scan (limited use)
  - Emergency patch (restore Humanity/RAM)

## 4. Controls & UX
- **Move:** Arrow keys / WASD (`hjkl` optional)
- **Interact/Confirm:** `Enter` / `e`
- **Inventory/Stats:** `i` (or tabbed panel)
- **Help:** `?`
- **Pause/Menu/Quit:** `Esc` / `q`
- **HUD:** RAM, CPU, Tokens, Humanity, floor/sector, status effects, message log
- **Screens:** Title, Game, Inventory/Shop modal or panel, Help, Game Over/Victory
- **Requirements:** readable at 80x24; no dependence on color alone; ASCII fallback for glyphs

## 5. Technical & Quality Targets
- **Stack:** Python 3.12+, `textual`, `rich` (stdlib `json`, `random`, `tomllib` for data/RNG)
- **Platform:** Linux, macOS, Windows terminals (ANSI-compatible)
- **Offline:** no network required
- **Persistence:** basic save/load of current run state
- **Stability:** clean terminal teardown on exit/exception; handle resize gracefully
- **Testing:** `pytest` unit tests for core logic (resource math, damage/drain, generation constraints, win/lose checks)

## 6. Acceptance Criteria
- [ ] Player can start a new run and reach win or lose state without crashes
- [ ] All 4 core resources are visible and meaningfully affect play
- [ ] 3 enemy types + 1 boss function with distinct behaviors
- [ ] At least 1 shop/upgrade interaction works
- [ ] Procedural generation produces a playable map (no unreachable objective/spawn issues)
- [ ] Score and cause-of-death/victory summary shown at end of run
- [ ] Save/load restores a run correctly
- [ ] Runs on Linux/macOS/Windows terminals with acceptable fallback rendering

## 7. Suggested Build Order
1. Project scaffold + terminal loop/state machine + input/render skeleton
2. Map/grid + player movement + camera/viewport + HUD
3. Resource system + pickups + basic logging
4. Enemies/turn logic + collisions + damage/drain/status effects
5. Shop/upgrades/items + economy (tokens)
6. Boss + win condition + balancing pass
7. Save/load + death/victory screens + polish/fallbacks/tests
8. Packaging/docs (run instructions, controls, release build)