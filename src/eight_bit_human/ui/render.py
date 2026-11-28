from __future__ import annotations

from rich.text import Text

from ..game.models import EnemyKind, GameState
from ..game.systems import EVENTS

ENEMY_INFO = {
    EnemyKind.LEAK_SLIME: (
        "LS",
        "Leak Slime",
        "Enemy: damages RAM and can cause a memory leak (damage over time).",
    ),
    EnemyKind.RATE_LIMITER: (
        "RL",
        "Rate Limiter",
        "Enemy: drains RAM and CPU (throttles your actions).",
    ),
    EnemyKind.PROMPT_INJECTOR: ("PI", "Prompt Injector", "Enemy: damages RAM and Humanity."),
    EnemyKind.HALLUCINATION_BOT: (
        "HB",
        "Hallucination Bot",
        "Enemy: damages RAM/Humanity and can disrupt CPU.",
    ),
    EnemyKind.MEMORY_LEAK_MONSTER: (
        "ML",
        "Memory Leak Monster",
        "Enemy: heavy RAM damage and severe leaks.",
    ),
    EnemyKind.CONTEXT_COLOSSUS: (
        "CC",
        "Context Window Colossus",
        "Boss (Sector 1): floods context, damages RAM/Humanity.",
    ),
    EnemyKind.GPU_OVERLORD: (
        "GO",
        "GPU Overlord",
        "Boss (Sector 2): monopolizes compute, damages RAM/CPU.",
    ),
    EnemyKind.MODEL_CANNOT_BE_STOPPED: (
        "MX",
        "The Model That Cannot Be Stopped",
        "Final Boss: massive RAM/Humanity/CPU pressure.",
    ),
}

PICKUP_INFO = {
    "ram": ("RM", "RAM Cache", "Loot: restores RAM (your life/health)."),
    "cpu": ("CP", "CPU Battery", "Loot: restores CPU cycles (used for moving/attacking)."),
    "token": ("TK", "Token Cache", "Loot: gives Tokens (currency for the shop)."),
    "humanity": ("HU", "Humanity Patch", "Loot: restores Humanity (0 = assimilation)."),
}

CHAR_TO_TILE = {
    "@": "player",
    "🙂": "player",
    "PL": "player",
    "P": "player",
    ".": "floor",
    "·": "floor",
    "· ": "floor",
    "#": "wall",
    "⬛": "wall",
    ">": "exit_open",
    "🚪": "exit_open",
    "EX": "exit_open",
    "X": "exit_open",
    "$": "shop",
    "🏪": "shop",
    "SH": "shop",
    "N": "npc",
    "💬": "npc",
    "NP": "npc",
    "R": "ram",
    "💾": "ram",
    "RM": "ram",
    "C": "cpu",
    "⚡": "cpu",
    "CP": "cpu",
    "T": "token",
    "🪙": "token",
    "TK": "token",
    "H": "humanity",
    "❤️": "humanity",
    "♥": "humanity",
    "HU": "humanity",
    "l": "leak_slime",
    "🦠": "leak_slime",
    "LS": "leak_slime",
    "s": "leak_slime",
    "r": "rate_limiter",
    "🚫": "rate_limiter",
    "RL": "rate_limiter",
    "p": "prompt_injector",
    "💉": "prompt_injector",
    "PI": "prompt_injector",
    "i": "prompt_injector",
    "h": "hallucination_bot",
    "🌀": "hallucination_bot",
    "HB": "hallucination_bot",
    "m": "memory_leak_monster",
    "🧟": "memory_leak_monster",
    "ML": "memory_leak_monster",
    "B": "boss_colossus",
    "👾": "boss_colossus",
    "CC": "boss_colossus",
    "G": "boss_overlord",
    "🤖": "boss_overlord",
    "GO": "boss_overlord",
    "M": "boss_model",
    "🧠": "boss_model",
    "MX": "boss_model",
}

TILE_LABELS = {
    "player": "PL You",
    "floor": "Floor",
    "wall": "Wall",
    "exit_open": "EX Exit (open)",
    "exit_locked": "EX Exit (locked)",
    "shop": "SH Shop",
    "npc": "NP Encounter",
    "ram": "RM RAM Cache",
    "cpu": "CP CPU Battery",
    "token": "TK Token Cache",
    "humanity": "HU Humanity Patch",
    "leak_slime": "LS Leak Slime",
    "rate_limiter": "RL Rate Limiter",
    "prompt_injector": "PI Prompt Injector",
    "hallucination_bot": "HB Hallucination Bot",
    "memory_leak_monster": "ML Memory Leak Monster",
    "boss_colossus": "CC Context Colossus",
    "boss_overlord": "GO GPU Overlord",
    "boss_model": "MX The Model That Cannot Be Stopped",
}

# 2-char wide labels preferred; fall back to 1-char when view is narrow.
TILE_RENDER_2: dict[str, tuple[str, str]] = {
    "floor": ("  ", "on grey15"),
    "wall": ("  ", "on grey35"),
    "player": ("PL", "bold black on cyan"),
    "exit_open": ("EX", "bold black on green3"),
    "exit_locked": ("EX", "bold black on dark_goldenrod"),
    "shop": ("SH", "bold black on yellow3"),
    "npc": ("NP", "bold white on dark_magenta"),
    "ram": ("RM", "bold black on green3"),
    "cpu": ("CP", "bold black on cyan3"),
    "token": ("TK", "bold black on gold3"),
    "humanity": ("HU", "bold white on red3"),
    "leak_slime": ("LS", "bold white on purple4"),
    "rate_limiter": ("RL", "bold white on dark_red"),
    "prompt_injector": ("PI", "bold white on rgb(140,60,20)"),
    "hallucination_bot": ("HB", "bold white on rgb(30,80,120)"),
    "memory_leak_monster": ("ML", "bold white on rgb(60,90,30)"),
    "boss_colossus": ("CC", "bold white on rgb(120,40,160)"),
    "boss_overlord": ("GO", "bold white on rgb(60,70,110)"),
    "boss_model": ("MX", "bold white on rgb(160,40,90)"),
}

TILE_RENDER_1: dict[str, tuple[str, str]] = {
    "floor": (" ", "on grey15"),
    "wall": (" ", "on grey35"),
    "player": ("P", "bold black on cyan"),
    "exit_open": ("X", "bold black on green3"),
    "exit_locked": ("X", "bold black on dark_goldenrod"),
    "shop": ("$", "bold black on yellow3"),
    "npc": ("N", "bold white on dark_magenta"),
    "ram": ("R", "bold black on green3"),
    "cpu": ("C", "bold black on cyan3"),
    "token": ("T", "bold black on gold3"),
    "humanity": ("H", "bold white on red3"),
    "leak_slime": ("s", "bold white on purple4"),
    "rate_limiter": ("r", "bold white on dark_red"),
    "prompt_injector": ("i", "bold white on rgb(140,60,20)"),
    "hallucination_bot": ("h", "bold white on rgb(30,80,120)"),
    "memory_leak_monster": ("m", "bold white on rgb(60,90,30)"),
    "boss_colossus": ("B", "bold white on rgb(120,40,160)"),
    "boss_overlord": ("G", "bold white on rgb(60,70,110)"),
    "boss_model": ("M", "bold white on rgb(160,40,90)"),
}


def _tile_name(ch: str, boss_alive: bool = True) -> str:
    name = CHAR_TO_TILE.get(ch, "floor")
    if name == "exit_open" and boss_alive:
        return "exit_locked"
    return name


def render_map(
    state: GameState,
    cursor: tuple[int, int] | None = None,
    view_w: int | None = None,
    view_h: int | None = None,
) -> Text:
    grid = [row[:] for row in state.tiles]

    for p in state.pickups:
        if (
            0 <= p.y < state.height
            and 0 <= p.x < state.width
            and (p.x, p.y) != (state.player.x, state.player.y)
        ):
            grid[p.y][p.x] = p.char

    for ev in state.events:
        if not ev.triggered and (ev.x, ev.y) != (state.player.x, state.player.y):
            grid[ev.y][ev.x] = ev.char

    for e in state.enemies:
        if e.alive:
            grid[e.y][e.x] = e.char
        elif e.is_boss and state.exit_pos == (e.x, e.y):
            grid[e.y][e.x] = ">"

    if state.shop_pos and state.shop_pos != (state.player.x, state.player.y):
        sx, sy = state.shop_pos
        grid[sy][sx] = "$"

    px, py = state.player.x, state.player.y
    if 0 <= py < state.height and 0 <= px < state.width:
        grid[py][px] = "@"

    # Default to compact 1-char tiles for 55-wide grids to avoid overflow/clipping.
    tile_map = TILE_RENDER_1
    if view_w and view_w > 0 and state.width > 0 and view_w >= state.width * 2:
        tile_map = TILE_RENDER_2

    out = Text()
    for y in range(state.height):
        for x in range(state.width):
            name = _tile_name(grid[y][x], state.boss_alive)
            label, style = tile_map.get(name, ("? ", ""))
            if cursor == (x, y):
                st = (style + " reverse").strip() if style else "reverse"
                out.append(label, style=st)
            else:
                out.append(label, style=style)
        if y < state.height - 1:
            out.append("\n")
    return out


def render_stats(state: GameState) -> Text:
    s = state.player.stats
    p = state.player
    t = Text()

    daily = "  [DAILY CHALLENGE]" if state.daily_challenge else ""
    t.append(f"SECTOR {state.sector_index}/{state.max_sectors}: {state.sector_name}", style="bold")
    if daily:
        t.append(daily, style="yellow")
    t.append(f"    TURN {state.turn}  SCORE {state.score}  TOKENS {s.tokens}\n")

    _append_meter(t, "RAM (life)", s.ram, s.ram_max, 12, "green")
    t.append("   ")
    _append_meter(t, "CPU (actions)", s.cpu, s.cpu_max, 10, "cyan")
    t.append("   ")
    _append_meter(t, "HUMANITY", s.humanity, s.humanity_max, 12, "magenta")
    t.append("\n")

    status_parts = []
    if p.status.get("leak", 0) > 0:
        status_parts.append(f"LEAKING:{p.status['leak']}t")
    if p.scan_reveals > 0:
        status_parts.append(f"SCANx{p.scan_reveals}")
    if "leak_patch" in p.upgrades:
        status_parts.append("PATCHED")
    if "ram_expand" in p.upgrades:
        status_parts.append("RAM+")
    if "cpu_tune" in p.upgrades:
        status_parts.append("CPU+")
    status_str = ", ".join(status_parts) if status_parts else "stable"

    t.append("STATUS: ", style="bold")
    if p.status.get("leak", 0) > 0:
        t.append(status_str, style="yellow")
    else:
        t.append(status_str)

    warnings = []
    enemies_alive = any(e.alive for e in state.enemies)
    if s.ram <= max(3, s.ram_max // 4):
        warnings.append("[! LOW RAM]")
    if s.humanity <= 25:
        warnings.append("[! HUMANITY CRITICAL]")
    if s.cpu <= 1 and enemies_alive:
        warnings.append("[! LOW CPU - wait with '.']")
    if warnings:
        t.append("  ")
        for i, w in enumerate(warnings):
            style = "red" if "CRITICAL" in w or "LOW RAM" in w else "yellow"
            t.append(w, style=style)
            if i < len(warnings) - 1:
                t.append(" ")

    t.append("\n")
    t.append("OBJECTIVE: ", style="bold")
    t.append(_objective_text(state))
    return t


def _append_meter(t: Text, label: str, val: int, max_val: int, width: int, color: str) -> None:
    max_val = max(1, max_val)
    ratio = max(0.0, min(1.0, val / max_val))
    filled = max(0, min(width, round(ratio * width)))
    bar_color = color
    if ratio <= 0.25:
        bar_color = "red"
    elif ratio <= 0.4:
        bar_color = "yellow"
    t.append(f"{label} [")
    t.append("#" * filled, style=bar_color)
    t.append("-" * (width - filled), style="grey42")
    t.append(f"] {val}/{max_val}")


def _objective_text(state: GameState) -> str:
    if state.ending_choice == "__PENDING__" and not state.boss_alive:
        return "Final boss defeated! Stand on EX and press e/Enter to choose your ending."
    if state.sector_index >= state.max_sectors and not state.boss_alive:
        return "Boss defeated! Reach EX and press e/Enter to choose your ending."
    if not state.boss_alive:
        return "Boss defeated! Reach EX to advance to the next sector."
    return "Defeat the sector boss to unlock/reveal EX (boss stands on EX), then advance."


def render_log(state: GameState, lines: int = 8) -> Text:
    out = Text()
    tail = state.logs[-lines:]
    if not tail:
        out.append("No events yet. Move to explore the sector.", style="dim")
        return out
    for i, line in enumerate(tail):
        out.append(line, style=_log_style(line))
        if i < len(tail) - 1:
            out.append("\n")
    return out


def _log_style(line: str) -> str:
    if line.startswith("FATAL:"):
        return "bold red"
    if line.startswith("BOSS DOWN") or line.startswith("DEFEATED") or line.startswith("ENDING:"):
        return "bold green"
    if line.startswith("BOSS:") or line.startswith("ENEMY:"):
        return "red"
    if line.startswith("COMBAT:"):
        return "yellow3"
    if line.startswith("LOOT:") or line.startswith("UPGRADE:") or line.startswith("PATCH:"):
        return "green"
    if line.startswith("SHOP:") or line.startswith("NPC:") or line.startswith("ENCOUNTER:"):
        return "magenta"
    if line.startswith("SCAN:") or line.startswith("LOOK:"):
        return "cyan"
    if line.startswith("STATUS:"):
        return "yellow"
    if line.startswith("EXIT:"):
        return "yellow"
    if line.startswith("SYSTEM:") or line.startswith("OBJECTIVE:"):
        return "cyan"
    if line.startswith("TIP:"):
        return "dim italic"
    return ""


def _enemy_at_pos(state: GameState, x: int, y: int):
    for e in state.enemies:
        if e.alive and e.x == x and e.y == y:
            return e
    return None


def _pickup_at_pos(state: GameState, x: int, y: int):
    for p in state.pickups:
        if p.x == x and p.y == y:
            return p
    return None


def _event_at_pos(state: GameState, x: int, y: int, include_triggered: bool = False):
    for ev in state.events:
        if ev.x == x and ev.y == y and (include_triggered or not ev.triggered):
            return ev
    return None


def _pickup_label(pickup) -> str:
    tile, name, _ = PICKUP_INFO.get(pickup.kind, ("floor", pickup.kind, "Loot."))
    label = TILE_LABELS.get(tile, name)
    return f"{label} (+{pickup.amount})"


def _enemy_label(enemy) -> str:
    tile, name, _ = ENEMY_INFO.get(enemy.kind, ("floor", enemy.name, "Hostile process."))
    label = TILE_LABELS.get(tile, name)
    tag = "BOSS" if enemy.is_boss else "enemy"
    return f"{label} ({tag}, HP {enemy.hp}/{enemy.max_hp})"


def describe_tile(state: GameState, x: int, y: int) -> list[str]:
    if not state.in_bounds(x, y):
        return [f"Tile ({x},{y}): out of bounds."]
    lines = [f"Tile ({x},{y})"]
    if (x, y) == (state.player.x, state.player.y):
        lines.append("YOU (PL) - your current position.")
    if state.shop_pos == (x, y):
        lines.append("SHOP (SH) - stand here and press 'e' or Enter to buy upgrades with Tokens.")
    if state.exit_pos == (x, y):
        if state.boss_alive:
            boss_here = _enemy_at_pos(state, x, y)
            if boss_here and boss_here.is_boss:
                lines.append(
                    "EXIT (EX) - LOCKED under the sector boss. Defeat the boss to reveal/open it."
                )
            else:
                lines.append("EXIT (EX) - LOCKED until the sector boss is defeated.")
        elif state.sector_index >= state.max_sectors:
            lines.append("FINAL EXIT (EX) - OPEN. Press 'e' or Enter to choose your ending.")
        else:
            lines.append("EXIT (EX) - OPEN. Step onto it to advance to the next sector.")
    ev = _event_at_pos(state, x, y)
    if ev:
        title = EVENTS.get(ev.event_id, {}).get("title", "Encounter")
        lines.append(f"ENCOUNTER (NP) - {title}. Stand here and press 'e' or Enter to interact.")
    pickup = _pickup_at_pos(state, x, y)
    if pickup:
        tile, name, desc = PICKUP_INFO.get(pickup.kind, ("floor", pickup.kind, "Loot."))
        label = TILE_LABELS.get(tile, name)
        lines.append(f"{label} (+{pickup.amount}) - {desc} Walk onto it to collect.")
    enemy = _enemy_at_pos(state, x, y)
    if enemy:
        tile, name, desc = ENEMY_INFO.get(enemy.kind, ("floor", enemy.name, "Hostile process."))
        label = TILE_LABELS.get(tile, name)
        tag = "BOSS" if enemy.is_boss else "ENEMY"
        lines.append(
            f"{label} [{tag}] HP {enemy.hp}/{enemy.max_hp} - {desc} Move into it to attack."
        )
    if len(lines) == 1:
        ch = state.tile_at(x, y)
        name = _tile_name(ch, state.boss_alive)
        label = TILE_LABELS.get(name, "Terrain")
        lines.append(f"{label}.")
    return lines


def _summarize_dir(state: GameState, x: int, y: int) -> str:
    if not state.in_bounds(x, y):
        return "out of bounds"
    parts: list[str] = []
    enemy = _enemy_at_pos(state, x, y)
    pickup = _pickup_at_pos(state, x, y)
    ev = _event_at_pos(state, x, y)

    if enemy:
        parts.append(f"{_enemy_label(enemy)} - bump into it to attack (2 CPU)")
    if pickup:
        parts.append(f"{_pickup_label(pickup)} - walk onto it to collect")
    if ev:
        parts.append("Encounter (NP) - stand here and press 'e' to interact")
    if state.shop_pos == (x, y):
        parts.append("Shop (SH) - stand here and press 'e' to buy upgrades")
    if state.exit_pos == (x, y):
        if state.boss_alive:
            boss_here = _enemy_at_pos(state, x, y)
            if boss_here and boss_here.is_boss:
                parts.append("Exit (EX) - LOCKED under boss (defeat boss to reveal)")
            else:
                parts.append("Exit (EX) - LOCKED (defeat boss first)")
        elif state.sector_index >= state.max_sectors:
            parts.append("Final Exit (EX) - press 'e' or Enter to choose ending")
        else:
            parts.append("Exit (EX) - step onto it to advance sector")
    name = _tile_name(state.tile_at(x, y), state.boss_alive)
    if name == "wall" and not parts:
        parts.append("Wall - blocked")
    if not parts:
        parts.append("Empty floor - safe to move")
    return "; ".join(parts)


def _direction_to(from_pos: tuple[int, int], to_pos: tuple[int, int] | None) -> str:
    if not to_pos:
        return "unknown direction"
    fx, fy = from_pos
    tx, ty = to_pos
    dx = 0 if tx == fx else (1 if tx > fx else -1)
    dy = 0 if ty == fy else (1 if ty > fy else -1)
    names = {
        (0, -1): "North (up)",
        (0, 1): "South (down)",
        (-1, 0): "West (left)",
        (1, 0): "East (right)",
        (-1, -1): "North-West",
        (1, -1): "North-East",
        (-1, 1): "South-West",
        (1, 1): "South-East",
        (0, 0): "here",
    }
    return names.get((dx, dy), "unknown direction")


def render_context(state: GameState) -> Text:
    px, py = state.player.x, state.player.y
    t = Text()

    def section(title: str, style: str = "bold cyan") -> None:
        t.append(f"{title}\n", style=style)
        t.append("─" * 36 + "\n", style="dim")

    section("WHAT TO DO NOW")
    tips = _dynamic_tips(state)
    if tips:
        for tip in tips:
            t.append("• ", style="cyan")
            t.append(f"{tip}\n")
    else:
        t.append("  Explore, collect loot, and find the boss.\n", style="dim")
    t.append("\n")

    section("YOU ARE HERE", style="bold")
    t.append("Position: ", style="dim")
    t.append(f"({px}, {py})\n")
    here_lines = describe_tile(state, px, py)[1:]
    if here_lines:
        for line in here_lines:
            t.append("• ", style="cyan")
            t.append(f"{line}\n")
    else:
        t.append("  Nothing notable on this tile.\n", style="dim")
    t.append("\n")

    section("NEARBY TILES", style="bold")
    dirs = [
        ("Up", "North", 0, -1),
        ("Down", "South", 0, 1),
        ("Left", "West", -1, 0),
        ("Right", "East", 1, 0),
    ]
    for arrow, name, dx, dy in dirs:
        x, y = px + dx, py + dy
        t.append(f"{arrow} ({name})", style="bold cyan")
        t.append(f"  [{x},{y}]\n", style="dim")
        t.append(f"  {_summarize_dir(state, x, y)}\n\n")

    section("SYMBOL GUIDE", style="bold")
    _append_symbol_guide(t, state)
    t.append("\n")

    section("HOW TO PLAY", style="bold")
    steps = [
        "Move with Arrow keys / WASD / hjkl.",
        "Bump into enemies to attack (costs CPU).",
        "Wait with '.' or Space to recover CPU.",
        "Walk onto loot (RM/CP/TK/HU) to collect it.",
        "Stand on SH or NP and press 'e' to interact.",
        "Defeat the boss, then reach EX to advance or choose an ending.",
        "Press 'x' to inspect any tile if you're unsure.",
    ]
    for i, step in enumerate(steps, 1):
        t.append(f"{i}. ", style="cyan")
        t.append(f"{step}\n")
    t.append("Lose if RAM reaches 0 (OUT OF MEMORY) or Humanity reaches 0.\n", style="dim")
    t.append("\n")

    section("CONTROLS", style="bold")
    controls = [
        ("Move", "Arrows / WASD / hjkl"),
        ("Wait", ". or Space"),
        ("Interact", "e / Enter"),
        ("Inspect", "x"),
        ("Scan", "v"),
        ("Help", "?"),
        ("Save", "Ctrl+S"),
        ("Menu", "q / Esc"),
    ]
    for name, keys in controls:
        t.append(f"  {name:<10}", style="cyan")
        t.append(f"{keys}\n")

    return t


def _dynamic_tips(state: GameState) -> list[str]:
    tips: list[str] = []
    s = state.player.stats
    px, py = state.player.x, state.player.y
    enemies_alive = any(e.alive for e in state.enemies)

    if state.ending_choice == "__PENDING__" and not state.boss_alive:
        return ["Final boss is down. Stand on EX and press 'e' or Enter to choose your ending."]

    if state.exit_pos == (px, py):
        if state.boss_alive:
            tips.append("You're on EX but it's LOCKED. Defeat the sector boss first.")
        elif state.sector_index >= state.max_sectors:
            tips.append("You're on the final EX. Press 'e' or Enter to choose your ending.")
        else:
            tips.append(
                "You're on an open EX. Move off and back on, "
            "or press 'e' if prompted, to advance."
            )
    if state.shop_pos == (px, py):
        tips.append("You're on a SHOP (SH). Press 'e' or Enter to buy upgrades with Tokens.")
    if _event_at_pos(state, px, py):
        tips.append("You're on an ENCOUNTER (NP). Press 'e' or Enter to interact.")

    if s.cpu <= 1 and enemies_alive:
        tips.append("CPU is very low. Press '.' or Space to wait and recover CPU.")
    if s.ram <= max(3, s.ram_max // 4):
        tips.append("RAM is low! Avoid fights, collect RM loot, or buy upgrades at SH.")
    if s.humanity <= 25:
        tips.append("Humanity is critical! Collect HU loot or avoid Humanity-draining enemies.")

    if state.boss_alive:
        boss = next((e for e in state.enemies if e.is_boss and e.alive), None)
        if boss:
            d = _direction_to((px, py), (boss.x, boss.y))
            on_exit = state.exit_pos == (boss.x, boss.y)
            loc = "on the EX tile (EX hidden until defeated)" if on_exit else f"roughly to the {d}"
            tips.append(
                f"Boss alive: {_enemy_label(boss)} is {loc}. "
            "Defeat it to unlock/reveal EX."
            )
    else:
        d = _direction_to((px, py), state.exit_pos)
        tips.append(f"Boss defeated. Exit EX is roughly to the {d}.")

    for label, dx, dy in [("north", 0, -1), ("south", 0, 1), ("west", -1, 0), ("east", 1, 0)]:
        en = _enemy_at_pos(state, px + dx, py + dy)
        if en:
            tips.append(
                f"Enemy adjacent ({label}): {_enemy_label(en)}. "
                "Move into it to attack (costs 2 CPU)."
            )
            break

    if not tips:
        tips.append(
            "Explore the map, collect loot, find SH shops and NP encounters, then defeat the boss."
        )
    return tips[:5]


def _append_symbol_guide(t: Text, state: GameState) -> None:
    groups = [
        ("You & Terrain", ["player", "wall", "floor"]),
        ("Places", ["shop", "npc", "exit_open" if not state.boss_alive else "exit_locked"]),
        ("Loot", ["ram", "cpu", "token", "humanity"]),
        (
            "Enemies",
            [
                "leak_slime",
                "rate_limiter",
                "prompt_injector",
                "hallucination_bot",
                "memory_leak_monster",
            ],
        ),
        ("Bosses", ["boss_colossus", "boss_overlord", "boss_model"]),
    ]
    for gname, names in groups:
        t.append(f"{gname}\n", style="bold")
        for name in names:
            label2, style = TILE_RENDER_2.get(name, ("??", ""))
            label1, _ = TILE_RENDER_1.get(name, ("?", ""))
            desc = TILE_LABELS.get(name, name)
            t.append(f"  {label2}/{label1} ", style=style)
            t.append(f" {desc}\n")
        t.append("\n")


def render_inspect(state: GameState, x: int, y: int) -> Text:
    t = Text()
    t.append("INSPECT MODE\n", style="bold magenta")
    t.append(
        "Move cursor with arrows/WASD/hjkl to examine tiles. "
        "Press 'x' or Esc to return to play.\n\n",
        style="dim",
    )
    t.append(f"Cursor at tile ({x},{y}) - highlighted on the map\n", style="bold")
    for line in describe_tile(state, x, y)[1:]:
        t.append(f"  {line}\n")

    ev = _event_at_pos(state, x, y)
    if ev and ev.event_id in EVENTS:
        e = EVENTS[ev.event_id]
        t.append("\nEvent choices (stand on this tile and press 'e'):\n", style="bold")
        for k, ch in e.get("choices", {}).items():
            t.append(f"  {k}) {ch.get('label', '')}\n")

    if (
        state.exit_pos == (x, y)
        and not state.boss_alive
        and state.sector_index >= state.max_sectors
    ):
        t.append(
            "\nFinal extraction: interact here to choose one of 4 endings.\n", style="bold green"
        )

    t.append("\nTip: use this mode to understand any tile before moving onto it.", style="dim")
    return t


def render_legend() -> str:
    return "See INFO panel for full symbol guide."


def render_controls() -> str:
    return "Move: arrows/WASD/hjkl  Wait: .  Interact: e  Scan: v  Inspect: x  Help: ?  Menu: q"
