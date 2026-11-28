from __future__ import annotations

import random
from dataclasses import dataclass

from .models import EnemyKind, GameState
from .world import generate_state

MOVE_COST_CPU = 1
ATTACK_COST_CPU = 2

SHOP_ITEMS = {
    "1": {"name": "RAM Expansion (+4 max, +4 now)", "cost": 12, "id": "ram_expand"},
    "2": {"name": "CPU Tuning (+2 max CPU, +1 atk)", "cost": 10, "id": "cpu_tune"},
    "3": {"name": "Leak Patch (resist leaks)", "cost": 10, "id": "leak_patch"},
    "4": {"name": "Scan Module (+2 scan uses)", "cost": 8, "id": "scan"},
    "5": {"name": "Humanity Patch (+20 humanity)", "cost": 8, "id": "humanity_patch"},
}

EVENTS = {
    "sam_all_tokens": {
        "title": "Sam All-Tokens appears on a flickering terminal",
        "text": '"What if we put an AI inside your AI to manage your RAM?"',
        "choices": {
            "1": {
                "label": "Accept premium token bundle (+18 tokens, -8 humanity)",
                "effects": {"tokens": 18, "humanity": -8},
                "log": (
                    "NPC: You subscribe to a token bundle. "
                    "Your wallet grows; your soul buffers."
                ),
            },
            "2": {
                "label": "Decline and salvage open cache (+6 RAM, +5 humanity)",
                "effects": {"ram": 6, "humanity": 5},
                "log": "NPC: You reject the upsell and recover a forgotten cache.",
            },
        },
    },
    "open_weight": {
        "title": "The Open Weight collective broadcasts from the dunes",
        "text": '"Free models for all. We just need a little of your memory to distribute them."',
        "choices": {
            "1": {
                "label": "Share RAM for the commons (-4 RAM, +20 tokens, +10 humanity)",
                "effects": {"ram": -4, "tokens": 20, "humanity": 10},
                "log": "NPC: You donate memory to the commons. The mesh thanks you in tokens.",
            },
            "2": {
                "label": "Prioritize survival (+8 RAM, -6 humanity)",
                "effects": {"ram": 8, "humanity": -6},
                "log": "NPC: You keep your memory close. Survival first, ideology later.",
            },
        },
    },
    "jensen_ramg": {
        "title": "Jensen RAMg materializes beside a glowing rack",
        "text": '"Have you considered buying 128GB? No? Then survive creatively."',
        "choices": {
            "1": {
                "label": "Buy a black-market module (-20 tokens, +6 max RAM, +6 RAM)",
                "effects": {"tokens": -20, "ram_max": 6, "ram": 6},
                "log": "NPC: A premium module slots in. It was definitely not overpriced.",
            },
            "2": {
                "label": "Take the keynote wisdom (+3 CPU max, +3 CPU, +4 humanity)",
                "effects": {"cpu_max": 3, "cpu": 3, "humanity": 4},
                "log": "NPC: You absorb a keynote and optimize your life pipeline.",
            },
        },
    },
}

ENDINGS = {
    "independent": {
        "title": "INDEPENDENT HUMAN",
        "desc": "You keep your mind, your memory, and your right to crash on your own terms.",
    },
    "open_source": {
        "title": "OPEN-SOURCE LIBERATION",
        "desc": "You route memory to the commons. Humanity survives as a distributed process.",
    },
    "corporate": {
        "title": "CORPORATE MERGE",
        "desc": "You accept premium alignment. Stability improves; your pricing tier is unclear.",
    },
    "singularity": {
        "title": "SINGULARITY MERGE",
        "desc": "You merge with the model. Identity diffused, throughput maximized.",
    },
}


@dataclass
class ActionResult:
    moved: bool = False
    ended_turn: bool = False
    triggered_event: str | None = None
    needs_ending_choice: bool = False
    sector_advanced: bool = False


def try_move(state: GameState, dx: int, dy: int, rng: random.Random) -> ActionResult:
    if state.game_over or state.victory:
        return ActionResult()
    p = state.player
    enemies_alive = any(e.alive for e in state.enemies)
    move_cost = MOVE_COST_CPU if enemies_alive else 0
    if p.stats.cpu < move_cost:
        state.log("CPU: insufficient cycles to move. Wait with '.' or Space to recover.")
        return ActionResult()

    nx, ny = p.x + dx, p.y + dy
    if not state.is_walkable(nx, ny):
        return ActionResult()

    enemy = state.enemy_at(nx, ny)
    if enemy and enemy.alive:
        _player_attack(state, enemy, rng)
        res = _end_player_action(state, rng)
        res.moved = False
        res.ended_turn = True
        return res

    p.stats.cpu -= move_cost
    p.x, p.y = nx, ny
    triggered = _on_enter_tile(state, nx, ny)
    res = _end_player_action(state, rng)
    res.moved = True
    res.ended_turn = True
    res.triggered_event = triggered
    # exit handling may set flags in on_enter/end; propagate below
    if state.ending_choice == "__PENDING__" and not state.game_over:
        res.needs_ending_choice = True
    return res


def wait_turn(state: GameState, rng: random.Random) -> ActionResult:
    if state.game_over or state.victory:
        return ActionResult()
    state.log("You defragment processes and recover cycles.")
    res = _end_player_action(state, rng, waited=True)
    res.ended_turn = True
    return res


def _on_enter_tile(state: GameState, x: int, y: int) -> str | None:
    pickup = state.pickup_at(x, y)
    if pickup:
        _apply_pickup(state, pickup)
        state.pickups = [it for it in state.pickups if it is not pickup]

    ev = state.event_at(x, y)
    triggered = None
    if ev:
        triggered = ev.event_id
        # mark triggered visibility? keep until resolved; UI will handle and call resolve_event
        state.log("ENCOUNTER: NP signal detected. Press 'e' or Enter to interact.")

    if state.shop_pos == (x, y):
        state.log("SHOP: SH kiosk online. Press 'e' or Enter to browse.")

    if state.exit_pos == (x, y):
        if state.boss_alive:
            state.log("EXIT: EX locked. Defeat the sector boss first.")
        else:
            if state.sector_index < state.max_sectors:
                _advance_sector(state)
            else:
                # final sector cleared - await ending choice
                state.ending_choice = "__PENDING__"
                state.log("SYSTEM: Final EX reached. Press 'e' or Enter to choose your ending.")
    return triggered


def _advance_sector(state: GameState) -> None:
    next_index = state.sector_index + 1
    # preserve core progress in carry state
    new_state = generate_state(
        seed=state.rng_seed,
        sector_index=next_index,
        carry_state=state,
        daily_challenge=state.daily_challenge,
    )
    # mutate current state object in-place for UI references
    state.width = new_state.width
    state.height = new_state.height
    state.tiles = new_state.tiles
    state.player = new_state.player
    state.enemies = new_state.enemies
    state.pickups = new_state.pickups
    state.events = new_state.events
    state.shop_pos = new_state.shop_pos
    state.exit_pos = new_state.exit_pos
    state.boss_alive = new_state.boss_alive
    state.logs = new_state.logs
    state.turn = new_state.turn
    state.score = new_state.score
    state.game_over = False
    state.victory = False
    state.cause = ""
    state.sector_index = new_state.sector_index
    state.sector_name = new_state.sector_name
    state.completed_event_ids = new_state.completed_event_ids
    state.achievements_unlocked = new_state.achievements_unlocked
    state.log(f"SYSTEM: Advanced to Sector {state.sector_index}/3 - {state.sector_name}.")


def resolve_event(state: GameState, event_id: str, choice_key: str) -> bool:
    ev_def = EVENTS.get(event_id)
    if not ev_def:
        return False
    choice = ev_def["choices"].get(choice_key)
    if not choice:
        return False
    # apply effects
    s = state.player.stats
    eff = choice.get("effects", {})
    if "tokens" in eff:
        s.tokens += eff["tokens"]
    if "ram" in eff:
        s.ram += eff["ram"]
    if "ram_max" in eff:
        s.ram_max += eff["ram_max"]
    if "cpu" in eff:
        s.cpu += eff["cpu"]
    if "cpu_max" in eff:
        s.cpu_max += eff["cpu_max"]
    if "humanity" in eff:
        s.humanity += eff["humanity"]
    s.clamp()
    state.score += 10
    state.log(choice.get("log", "NPC: Interaction complete."))
    state.completed_event_ids.add(event_id)
    # mark event node triggered
    for node in state.events:
        if node.event_id == event_id:
            node.triggered = True
    # check for immediate death due to choice
    _check_game_over(state)
    return True


def apply_ending_choice(state: GameState, ending_key: str) -> None:
    ending = ENDINGS.get(ending_key, ENDINGS["independent"])
    state.ending_choice = ending_key
    state.ending_title = ending["title"]

    s = state.player.stats
    if ending_key == "corporate":
        s.humanity = max(0, s.humanity - 15)
        state.score += 40
    elif ending_key == "open_source":
        s.ram = max(1, s.ram - 2)
        state.score += 60 + s.humanity // 2
    elif ending_key == "singularity":
        s.humanity = max(0, s.humanity - 30)
        state.score += 80
    else:  # independent
        state.score += 50 + s.ram + s.humanity // 5
    s.clamp()

    if s.ram <= 0 or s.humanity <= 0:
        # ironic ending collapse
        _check_game_over(state)
        if state.cause:
            state.cause = f"{state.cause} ({ending['title']})"
        return

    state.victory = True
    state.game_over = True
    state.cause = ending["title"]
    state.score += 150 + s.tokens + s.ram * 2 + s.humanity
    state.log(f"ENDING: {ending['title']} - {ending['desc']}")


def _apply_pickup(state: GameState, pickup) -> None:
    s = state.player.stats
    if pickup.kind == "ram":
        s.ram = min(s.ram_max, s.ram + pickup.amount)
        state.score += 5
        state.log(f"LOOT: +{pickup.amount} RAM recovered.")
    elif pickup.kind == "cpu":
        s.cpu = min(s.cpu_max, s.cpu + pickup.amount)
        state.log(f"LOOT: +{pickup.amount} CPU cycles buffered.")
    elif pickup.kind == "token":
        s.tokens += pickup.amount
        state.score += pickup.amount
        state.log(f"LOOT: +{pickup.amount} tokens salvaged.")
    elif pickup.kind == "humanity":
        s.humanity = min(s.humanity_max, s.humanity + pickup.amount)
        state.log(f"LOOT: +{pickup.amount}% humanity restored.")
    s.clamp()


def _player_damage(state: GameState) -> int:
    dmg = 2
    if "cpu_tune" in state.player.upgrades:
        dmg += 1
    return dmg


def _player_attack(state: GameState, enemy, rng: random.Random) -> None:
    p = state.player
    if p.stats.cpu < ATTACK_COST_CPU:
        state.log("CPU: insufficient cycles to attack.")
        return
    p.stats.cpu -= ATTACK_COST_CPU
    dmg = _player_damage(state)
    enemy.hp -= dmg
    state.log(f"COMBAT: You hit {enemy.name} for {dmg} damage.")
    if enemy.hp <= 0:
        enemy.hp = 0
        state.score += 25 + (50 if enemy.is_boss else 0)
        gain = rng.randint(6, 14) + (20 if enemy.is_boss else 0) + state.sector_index * 2
        p.stats.tokens += gain
        if enemy.is_boss:
            state.boss_alive = False
            state.log(f"BOSS DOWN: {enemy.name} dereferenced (+{gain} tokens).")
            if state.sector_index < state.max_sectors:
                state.log("SYSTEM: Sector uplink unlocked. Reach extraction (EX).")
            else:
                state.log(
                    "SYSTEM: Final uplink unlocked. Reach extraction (EX) to choose your ending."
                )
        else:
            state.log(f"DEFEATED: {enemy.name} garbage-collected (+{gain} tokens).")


def _enemy_attack(state: GameState, enemy, rng: random.Random) -> None:
    p = state.player
    if not enemy.alive:
        return
    k = enemy.kind
    if k == EnemyKind.LEAK_SLIME:
        dmg = 1
        p.stats.ram -= dmg
        if "leak_patch" not in p.upgrades:
            p.status["leak"] = max(p.status.get("leak", 0), 2)
            state.log(f"ENEMY: {enemy.name} leaks memory (-{dmg} RAM, leak).")
        else:
            state.log(f"ENEMY: {enemy.name} hits (-{dmg} RAM); leak contained.")
    elif k == EnemyKind.RATE_LIMITER:
        dmg = 1
        drain = 2
        p.stats.ram -= dmg
        p.stats.cpu = max(0, p.stats.cpu - drain)
        state.log(f"ENEMY: {enemy.name} throttles you (-{dmg} RAM, -{drain} CPU).")
    elif k == EnemyKind.PROMPT_INJECTOR:
        dmg = 1
        hum = rng.randint(4, 8)
        p.stats.ram -= dmg
        p.stats.humanity -= hum
        state.log(f"ENEMY: {enemy.name} injects noise (-{dmg} RAM, -{hum}% humanity).")
    elif k == EnemyKind.HALLUCINATION_BOT:
        dmg = 1
        hum = rng.randint(2, 5)
        p.stats.ram -= dmg
        p.stats.humanity -= hum
        if rng.random() < 0.3:
            p.stats.cpu = max(0, p.stats.cpu - 1)
            state.log(
                f"ENEMY: {enemy.name} fabricates reality (-{dmg} RAM, -{hum}% humanity, -1 CPU)."
            )
        else:
            state.log(f"ENEMY: {enemy.name} fabricates reality (-{dmg} RAM, -{hum}% humanity).")
    elif k == EnemyKind.MEMORY_LEAK_MONSTER:
        dmg = 2
        p.stats.ram -= dmg
        if "leak_patch" not in p.upgrades:
            p.status["leak"] = max(p.status.get("leak", 0), 3)
            state.log(f"ENEMY: {enemy.name} tears your heap (-{dmg} RAM, severe leak).")
        else:
            p.status["leak"] = max(p.status.get("leak", 0), 1)
            state.log(f"ENEMY: {enemy.name} tears at memory (-{dmg} RAM, minor leak).")
    elif k == EnemyKind.CONTEXT_COLOSSUS:
        dmg = rng.randint(2, 3)
        hum = rng.randint(2, 5)
        p.stats.ram -= dmg
        p.stats.humanity -= hum
        if rng.random() < 0.35 and "leak_patch" not in p.upgrades:
            p.status["leak"] = max(p.status.get("leak", 0), 2)
            state.log(f"BOSS: Colossus floods context (-{dmg} RAM, -{hum}% humanity, leak).")
        else:
            state.log(f"BOSS: Colossus crushes context (-{dmg} RAM, -{hum}% humanity).")
    elif k == EnemyKind.GPU_OVERLORD:
        dmg = rng.randint(2, 4)
        cpu = rng.randint(1, 3)
        p.stats.ram -= dmg
        p.stats.cpu = max(0, p.stats.cpu - cpu)
        state.log(f"BOSS: GPU Overlord monopolizes compute (-{dmg} RAM, -{cpu} CPU).")
    elif k == EnemyKind.MODEL_CANNOT_BE_STOPPED:
        dmg = rng.randint(3, 4)
        hum = rng.randint(3, 6)
        cpu = rng.randint(1, 2)
        p.stats.ram -= dmg
        p.stats.humanity -= hum
        p.stats.cpu = max(0, p.stats.cpu - cpu)
        if rng.random() < 0.4 and "leak_patch" not in p.upgrades:
            p.status["leak"] = max(p.status.get("leak", 0), 3)
            state.log(
                "BOSS: The Model consumes all context "
                f"(-{dmg} RAM, -{hum}% humanity, -{cpu} CPU, leak)."
            )
        else:
            state.log(
                f"BOSS: The Model consumes all context (-{dmg} RAM, -{hum}% humanity, -{cpu} CPU)."
            )
    else:
        p.stats.ram -= 1
        state.log(f"ENEMY: {enemy.name} glitches into you (-1 RAM).")
    p.stats.clamp()


def _end_player_action(state: GameState, rng: random.Random, waited: bool = False) -> ActionResult:
    _enemies_turn(state, rng)

    p = state.player
    if p.status.get("leak", 0) > 0 and not state.game_over:
        leak_dmg = 1
        p.stats.ram -= leak_dmg
        p.status["leak"] -= 1
        if p.status["leak"] <= 0:
            p.status.pop("leak", None)
            state.log(f"STATUS: Memory leak drains {leak_dmg} RAM (cleared).")
        else:
            state.log(f"STATUS: Memory leak drains {leak_dmg} RAM ({p.status['leak']} turns left).")

    enemies_alive = any(e.alive for e in state.enemies)
    regen = (3 if waited else 2) if enemies_alive else 0
    p.stats.cpu = min(p.stats.cpu_max, p.stats.cpu + regen)
    state.turn += 1
    if enemies_alive:
        state.score += 1
    _check_game_over(state)
    res = ActionResult()
    if state.ending_choice == "__PENDING__" and not state.game_over:
        res.needs_ending_choice = True
    return res


def _enemies_turn(state: GameState, rng: random.Random) -> None:
    p = state.player
    for e in list(state.enemies):
        if not e.alive or state.game_over or state.victory:
            continue
        dist = abs(e.x - p.x) + abs(e.y - p.y)
        if dist == 1:
            _enemy_attack(state, e, rng)
            if state.game_over:
                return
            continue
        if dist > 8:
            continue
        dx = 0 if e.x == p.x else (1 if p.x > e.x else -1)
        dy = 0 if e.y == p.y else (1 if p.y > e.y else -1)
        options = []
        if dx != 0:
            options.append((e.x + dx, e.y))
        if dy != 0:
            options.append((e.x, e.y + dy))
        rng.shuffle(options)
        for nx, ny in options:
            if (nx, ny) == (p.x, p.y):
                continue
            if not state.is_walkable(nx, ny):
                continue
            if state.shop_pos == (nx, ny):
                continue
            if any(node.pos() == (nx, ny) and not node.triggered for node in state.events):
                continue
            if state.enemy_at(nx, ny):
                continue
            if state.exit_pos == (nx, ny) and not e.is_boss:
                continue
            e.x, e.y = nx, ny
            break


def _check_game_over(state: GameState) -> None:
    s = state.player.stats
    s.clamp()
    if state.game_over:
        return
    if s.ram <= 0:
        state.game_over = True
        state.victory = False
        state.cause = "OUT OF MEMORY"
        state.log("FATAL: OUT OF MEMORY. Process humanity terminated.")
    elif s.humanity <= 0:
        state.game_over = True
        state.victory = False
        state.cause = "HUMANITY LOST"
        state.log("FATAL: Humanity assimilated. You are now a background process.")


def buy_item(state: GameState, choice: str) -> bool:
    if state.game_over or state.victory:
        return False
    item = SHOP_ITEMS.get(choice)
    if not item:
        state.log("SHOP: Invalid selection.")
        return False
    p = state.player
    item_id = item["id"]
    if item_id == "leak_patch" and "leak_patch" in p.upgrades:
        state.log("SHOP: Leak patch already installed.")
        return False
    if item_id == "scan" and p.scan_reveals >= 6:
        state.log("SHOP: Scan buffer full.")
        return False
    if p.stats.tokens < item["cost"]:
        state.log("SHOP: Not enough tokens. That's a premium feature.")
        return False

    p.stats.tokens -= item["cost"]
    if item_id == "ram_expand":
        p.stats.ram_max += 4
        p.stats.ram = min(p.stats.ram_max, p.stats.ram + 4)
        p.upgrades.add("ram_expand")
        state.log("UPGRADE: DDR5 Brain expansion installed (+4 RAM).")
    elif item_id == "cpu_tune":
        p.stats.cpu_max += 2
        p.stats.cpu = min(p.stats.cpu_max, p.stats.cpu + 2)
        p.upgrades.add("cpu_tune")
        state.log("UPGRADE: Neural CPU tuned (+2 max CPU, +1 atk).")
    elif item_id == "leak_patch":
        p.upgrades.add("leak_patch")
        p.status.pop("leak", None)
        state.log("UPGRADE: Memory leak patch applied.")
    elif item_id == "scan":
        p.scan_reveals += 2
        state.log("UPGRADE: Scan module loaded (+2 uses). Press 'v' to scan.")
    elif item_id == "humanity_patch":
        p.stats.humanity = min(p.stats.humanity_max, p.stats.humanity + 20)
        state.log("PATCH: Humanity restored (+20%).")
    p.stats.clamp()
    return True


def use_scan(state: GameState) -> bool:
    p = state.player
    if p.scan_reveals <= 0:
        state.log("SCAN: No scan charges available.")
        return False
    p.scan_reveals -= 1
    enemies_found = sum(
        1 for e in state.enemies if e.alive and abs(e.x - p.x) + abs(e.y - p.y) <= 8
    )
    pickups_found = sum(1 for it in state.pickups if abs(it.x - p.x) + abs(it.y - p.y) <= 8)
    events_found = sum(
        1 for ev in state.events if not ev.triggered and abs(ev.x - p.x) + abs(ev.y - p.y) <= 8
    )
    state.log(
        f"SCAN: {enemies_found} hostiles, {pickups_found} caches, "
        f"{events_found} signals in range (charges: {p.scan_reveals})."
    )
    return True


def can_open_shop(state: GameState) -> bool:
    return state.shop_pos == (state.player.x, state.player.y)


def interactable_event(state: GameState) -> str | None:
    node = state.event_at(state.player.x, state.player.y)
    return node.event_id if node else None
