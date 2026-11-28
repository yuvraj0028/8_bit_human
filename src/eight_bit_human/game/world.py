from __future__ import annotations

import random

from .models import EnemyKind, Entity, EventNode, GameState, ItemPickup, Player, Stats, Tile

SECTOR_CONFIG = {
    1: {
        "name": "GPU Graveyard",
        "width": 55,
        "height": 33,
        "boss": {
            "kind": EnemyKind.CONTEXT_COLOSSUS,
            "char": "CC",
            "hp": 14,
            "name": "Context Window Colossus",
        },
        "enemies": [
            (EnemyKind.LEAK_SLIME, "LS", 4),
            (EnemyKind.RATE_LIMITER, "RL", 5),
            (EnemyKind.PROMPT_INJECTOR, "PI", 4),
        ],
        "events": ["sam_all_tokens"],
        "intro": "SYSTEM: Sector 1 - GPU Graveyard loaded. RAM is scarce, danger is plentiful.",
        "objective": "OBJECTIVE: Defeat the Context Window Colossus and reach extraction (EX).",
    },
    2: {
        "name": "Token Desert",
        "width": 55,
        "height": 33,
        "boss": {"kind": EnemyKind.GPU_OVERLORD, "char": "GO", "hp": 18, "name": "GPU Overlord"},
        "enemies": [
            (EnemyKind.LEAK_SLIME, "LS", 5),
            (EnemyKind.RATE_LIMITER, "RL", 6),
            (EnemyKind.HALLUCINATION_BOT, "HB", 5),
            (EnemyKind.PROMPT_INJECTOR, "PI", 5),
        ],
        "events": ["open_weight"],
        "intro": "SYSTEM: Sector 2 - Token Desert online. Inflation detected, compute contested.",
        "objective": "OBJECTIVE: Defeat the GPU Overlord and proceed to the next uplink (EX).",
    },
    3: {
        "name": "Cloud Kingdom",
        "width": 55,
        "height": 33,
        "boss": {
            "kind": EnemyKind.MODEL_CANNOT_BE_STOPPED,
            "char": "MX",
            "hp": 22,
            "name": "The Model That Cannot Be Stopped",
        },
        "enemies": [
            (EnemyKind.RATE_LIMITER, "RL", 6),
            (EnemyKind.HALLUCINATION_BOT, "HB", 6),
            (EnemyKind.PROMPT_INJECTOR, "PI", 6),
            (EnemyKind.MEMORY_LEAK_MONSTER, "ML", 7),
        ],
        "events": ["jensen_ramg"],
        "intro": "SYSTEM: Sector 3 - Cloud Kingdom breached. Singularity pressure rising.",
        "objective": (
            "OBJECTIVE: Defeat The Model That Cannot Be Stopped "
            "and choose humanity's path at extraction (EX)."
        ),
    },
}


def _carve_room(tiles: list[list[str]], x: int, y: int, w: int, h: int) -> None:
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if 0 <= yy < len(tiles) and 0 <= xx < len(tiles[0]):
                tiles[yy][xx] = Tile.FLOOR.value


def _generate_tiles(width: int, height: int, rng: random.Random) -> list[list[str]]:
    tiles = [[Tile.WALL.value for _ in range(width)] for _ in range(height)]
    rooms: list[tuple[int, int, int, int]] = []
    room_count = max(10, (width * height) // 50) + rng.randint(0, 3)
    max_rw = min(9, max(4, width // 5))
    max_rh = min(7, max(4, height // 4))
    for _ in range(room_count):
        rw = rng.randint(3, max_rw)
        rh = rng.randint(3, max_rh)
        rx = rng.randint(1, max(1, width - rw - 2))
        ry = rng.randint(1, max(1, height - rh - 2))
        _carve_room(tiles, rx, ry, rw, rh)
        rooms.append((rx, ry, rw, rh))

    centers = [(rx + rw // 2, ry + rh // 2) for rx, ry, rw, rh in rooms]
    for i in range(1, len(centers)):
        x1, y1 = centers[i - 1]
        x2, y2 = centers[i]
        if rng.random() < 0.5:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                tiles[y1][x] = Tile.FLOOR.value
            for y in range(min(y1, y2), max(y1, y2) + 1):
                tiles[y][x2] = Tile.FLOOR.value
        else:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                tiles[y][x1] = Tile.FLOOR.value
            for x in range(min(x1, x2), max(x1, x2) + 1):
                tiles[y2][x] = Tile.FLOOR.value

    # extra random corridors for openness
    extra_corridors = max(2, (width * height) // 250)
    for _ in range(extra_corridors):
        if not centers:
            break
        x1, y1 = rng.choice(centers)
        x2, y2 = rng.choice(centers)
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 < y1 < height - 1:
                tiles[y1][x] = Tile.FLOOR.value
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 < x2 < width - 1:
                tiles[y][x2] = Tile.FLOOR.value

    for x in range(width):
        tiles[0][x] = Tile.WALL.value
        tiles[height - 1][x] = Tile.WALL.value
    for y in range(height):
        tiles[y][0] = Tile.WALL.value
        tiles[y][width - 1] = Tile.WALL.value

    floor = [(x, y) for y in range(height) for x in range(width) if tiles[y][x] == Tile.FLOOR.value]
    min_floor = max(50, (width * height) // 8)
    if len(floor) < min_floor:
        for x in range(1, width - 1):
            tiles[height // 2][x] = Tile.FLOOR.value
            tiles[max(1, height // 2 - 1)][x] = Tile.FLOOR.value
        for y in range(1, height - 1):
            tiles[y][width // 2] = Tile.FLOOR.value
            tiles[y][max(1, width // 2 - 1)] = Tile.FLOOR.value
    return tiles


def generate_state(
    seed: int | None = None,
    sector_index: int = 1,
    carry_state: GameState | None = None,
    daily_challenge: bool = False,
    width: int | None = None,
    height: int | None = None,
) -> GameState:
    cfg = SECTOR_CONFIG[sector_index]
    width = width if width is not None else cfg.get("width", 55)
    height = height if height is not None else cfg.get("height", 33)
    base_seed = seed if seed is not None else random.randint(0, 2**31 - 1)
    rng = random.Random(base_seed + sector_index * 9973)

    tiles = _generate_tiles(width, height, rng)
    floor = [(x, y) for y in range(height) for x in range(width) if tiles[y][x] == Tile.FLOOR.value]
    rng.shuffle(floor)

    if not floor:
        player_pos = (1, 1)
    else:
        player_pos = floor.pop()

    shop_pos = floor.pop() if floor else player_pos
    tiles[shop_pos[1]][shop_pos[0]] = Tile.SHOP.value

    if floor:
        floor.sort(
            key=lambda p: abs(p[0] - player_pos[0]) + abs(p[1] - player_pos[1]), reverse=True
        )
        exit_pos = floor.pop(0)
    else:
        exit_pos = shop_pos
    tiles[exit_pos[1]][exit_pos[0]] = Tile.EXIT.value

    if carry_state is None:
        stats = Stats()
        if daily_challenge:
            stats.ram = 12
            stats.ram_max = 12
            stats.tokens = 2
        player = Player(x=player_pos[0], y=player_pos[1], stats=stats)
        logs = [
            cfg["intro"],
            cfg["objective"],
            "TIP: You are 'PL'. Use arrows/WASD to move. Bump enemies to attack (costs CPU).",
            (
                "TIP: Walk onto RM/CP/TK/HU to collect loot. "
                "Stand on SH or NP and press 'e' to interact."
            ),
            (
                "TIP: Press 'x' to inspect tiles. Map uses letters: "
                "PL you, EX exit, SH shop, NP encounter, RM/CP/TK/HU loot."
            ),
        ]
        if daily_challenge:
            logs.insert(1, f"SYSTEM: DAILY CHALLENGE seed {base_seed} - limited RAM, no excuses.")
        turn = 0
        score = 0
        completed_events: set[str] = set()
        achievements_unlocked: list[str] = []
    else:
        ps = carry_state.player.stats
        player = Player(
            x=player_pos[0],
            y=player_pos[1],
            stats=Stats(
                ram=min(ps.ram_max, max(ps.ram, ps.ram_max // 2)),
                ram_max=ps.ram_max,
                cpu=ps.cpu_max,
                cpu_max=ps.cpu_max,
                tokens=ps.tokens,
                humanity=ps.humanity,
                humanity_max=ps.humanity_max,
            ),
            upgrades=set(carry_state.player.upgrades),
            status={k: v for k, v in carry_state.player.status.items() if k != "leak" or v > 0},
            scan_reveals=carry_state.player.scan_reveals,
        )
        logs = list(carry_state.logs[-12:]) + [
            cfg["intro"],
            cfg["objective"],
            "TIP: New sector loaded - explore, gear up, defeat the boss, reach EX.",
        ]
        turn = carry_state.turn
        score = carry_state.score + 50 * (sector_index - 1)
        completed_events = set(carry_state.completed_event_ids)
        achievements_unlocked = list(carry_state.achievements_unlocked)

    enemies: list[Entity] = []
    for kind, ch, hp in cfg["enemies"]:
        if not floor:
            break
        pos = floor.pop(rng.randrange(len(floor)))
        enemies.append(
            Entity(x=pos[0], y=pos[1], char=ch, name=kind.value, hp=hp, max_hp=hp, kind=kind)
        )

    b = cfg["boss"]
    boss = Entity(
        x=exit_pos[0],
        y=exit_pos[1],
        char=b["char"],
        name=b["name"],
        hp=b["hp"],
        max_hp=b["hp"],
        kind=b["kind"],
        is_boss=True,
    )
    enemies.append(boss)

    events: list[EventNode] = []
    event_ids = [eid for eid in cfg.get("events", []) if eid not in completed_events]
    if event_ids and floor:
        ev_pos = floor.pop(rng.randrange(len(floor)))
        events.append(
            EventNode(x=ev_pos[0], y=ev_pos[1], event_id=event_ids[0], char=Tile.NPC.value)
        )

    pickups: list[ItemPickup] = []
    bonus = sector_index - 1
    area_scale = 1
    if width * height >= 1500:
        area_scale = 2
    if width * height >= 2800:
        area_scale = 3
    pickup_specs = (
        [("ram", Tile.RAM.value, 4 + bonus)] * ((5 + bonus) * area_scale)
        + [("cpu", Tile.CPU.value, 4)] * (4 * area_scale)
        + [("token", Tile.TOKEN.value, 8 + 2 * bonus)] * (5 * area_scale)
        + [("humanity", Tile.HUMANITY.value, 10)] * (3 * area_scale)
    )
    for kind, ch, amount in pickup_specs:
        if not floor:
            break
        pos = floor.pop(rng.randrange(len(floor)))
        pickups.append(ItemPickup(x=pos[0], y=pos[1], kind=kind, char=ch, amount=amount))

    state = GameState(
        width=width,
        height=height,
        tiles=tiles,
        player=player,
        enemies=enemies,
        pickups=pickups,
        events=events,
        shop_pos=shop_pos,
        exit_pos=exit_pos,
        boss_alive=True,
        logs=logs,
        turn=turn,
        score=score,
        rng_seed=base_seed,
        game_over=False,
        victory=False,
        cause="",
        sector_index=sector_index,
        sector_name=cfg["name"],
        max_sectors=3,
        completed_event_ids=completed_events,
        daily_challenge=daily_challenge if carry_state is None else carry_state.daily_challenge,
        ending_choice=carry_state.ending_choice if carry_state else "",
        ending_title=carry_state.ending_title if carry_state else "",
        achievements_unlocked=achievements_unlocked,
    )
    state.player.stats.clamp()
    return state
