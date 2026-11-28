from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Tile(Enum):
    FLOOR = "· "
    WALL = "#"
    EXIT = ">"
    SHOP = "$"
    NPC = "N"
    PLAYER = "@"
    RAM = "R"
    CPU = "C"
    TOKEN = "T"
    HUMANITY = "H"


class EnemyKind(str, Enum):
    LEAK_SLIME = "Leak Slime"
    RATE_LIMITER = "Rate Limiter"
    PROMPT_INJECTOR = "Prompt Injector"
    HALLUCINATION_BOT = "Hallucination Bot"
    MEMORY_LEAK_MONSTER = "Memory Leak Monster"
    CONTEXT_COLOSSUS = "Context Window Colossus"
    GPU_OVERLORD = "GPU Overlord"
    MODEL_CANNOT_BE_STOPPED = "The Model That Cannot Be Stopped"


@dataclass
class Stats:
    ram: int = 16
    ram_max: int = 16
    cpu: int = 10
    cpu_max: int = 10
    tokens: int = 0
    humanity: int = 100
    humanity_max: int = 100

    def clamp(self) -> None:
        self.ram = max(0, min(self.ram, self.ram_max))
        self.cpu = max(0, min(self.cpu, self.cpu_max))
        self.humanity = max(0, min(self.humanity, self.humanity_max))
        self.tokens = max(0, self.tokens)

    @property
    def alive(self) -> bool:
        return self.ram > 0 and self.humanity > 0


@dataclass
class Entity:
    x: int
    y: int
    char: str
    name: str
    hp: int = 1
    max_hp: int = 1
    kind: EnemyKind | None = None
    is_boss: bool = False

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)


@dataclass
class ItemPickup:
    x: int
    y: int
    kind: str  # ram, cpu, token, humanity
    char: str
    amount: int

    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)


@dataclass
class EventNode:
    x: int
    y: int
    event_id: str
    char: str = "N"
    triggered: bool = False

    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)


@dataclass
class Player:
    x: int
    y: int
    stats: Stats = field(default_factory=Stats)
    upgrades: set[str] = field(default_factory=set)
    status: dict[str, int] = field(default_factory=dict)  # e.g. leak
    scan_reveals: int = 0

    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)


@dataclass
class GameState:
    width: int
    height: int
    tiles: list[list[str]]
    player: Player
    enemies: list[Entity] = field(default_factory=list)
    pickups: list[ItemPickup] = field(default_factory=list)
    events: list[EventNode] = field(default_factory=list)
    shop_pos: tuple[int, int] | None = None
    exit_pos: tuple[int, int] | None = None
    boss_alive: bool = True
    logs: list[str] = field(default_factory=lambda: ["SYSTEM: Boot sequence complete. Survive."])
    turn: int = 0
    score: int = 0
    rng_seed: int = 0
    game_over: bool = False
    victory: bool = False
    cause: str = ""
    sector_index: int = 1
    sector_name: str = "GPU Graveyard"
    max_sectors: int = 3
    completed_event_ids: set[str] = field(default_factory=set)
    daily_challenge: bool = False
    ending_choice: str = ""
    ending_title: str = ""
    achievements_unlocked: list[str] = field(default_factory=list)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, x: int, y: int) -> bool:
        if not self.in_bounds(x, y):
            return False
        return self.tiles[y][x] not in {Tile.WALL.value, "#"}

    def tile_at(self, x: int, y: int) -> str:
        return self.tiles[y][x]

    def log(self, msg: str) -> None:
        self.logs.append(msg)
        if len(self.logs) > 120:
            self.logs = self.logs[-120:]

    def enemy_at(self, x: int, y: int) -> Entity | None:
        for e in self.enemies:
            if e.alive and e.x == x and e.y == y:
                return e
        return None

    def pickup_at(self, x: int, y: int) -> ItemPickup | None:
        for p in self.pickups:
            if p.x == x and p.y == y:
                return p
        return None

    def event_at(self, x: int, y: int) -> EventNode | None:
        for ev in self.events:
            if not ev.triggered and ev.x == x and ev.y == y:
                return ev
        return None

    def to_dict(self) -> dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "tiles": self.tiles,
            "player": {
                "x": self.player.x,
                "y": self.player.y,
                "stats": asdict(self.player.stats),
                "upgrades": sorted(self.player.upgrades),
                "status": self.player.status,
                "scan_reveals": self.player.scan_reveals,
            },
            "enemies": [
                asdict(e) | {"kind": e.kind.value if e.kind else None} for e in self.enemies
            ],
            "pickups": [asdict(p) for p in self.pickups],
            "events": [asdict(ev) for ev in self.events],
            "shop_pos": list(self.shop_pos) if self.shop_pos else None,
            "exit_pos": list(self.exit_pos) if self.exit_pos else None,
            "boss_alive": self.boss_alive,
            "logs": self.logs,
            "turn": self.turn,
            "score": self.score,
            "rng_seed": self.rng_seed,
            "game_over": self.game_over,
            "victory": self.victory,
            "cause": self.cause,
            "sector_index": self.sector_index,
            "sector_name": self.sector_name,
            "max_sectors": self.max_sectors,
            "completed_event_ids": sorted(self.completed_event_ids),
            "daily_challenge": self.daily_challenge,
            "ending_choice": self.ending_choice,
            "ending_title": self.ending_title,
            "achievements_unlocked": self.achievements_unlocked,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GameState":
        s = data["player"]["stats"]
        player = Player(
            x=data["player"]["x"],
            y=data["player"]["y"],
            stats=Stats(**s),
            upgrades=set(data["player"].get("upgrades", [])),
            status=dict(data["player"].get("status", {})),
            scan_reveals=int(data["player"].get("scan_reveals", 0)),
        )
        enemies: list[Entity] = []
        for e in data.get("enemies", []):
            kind_val = e.get("kind")
            kind = EnemyKind(kind_val) if kind_val else None
            enemies.append(
                Entity(
                    x=e["x"],
                    y=e["y"],
                    char=e.get("char", "e"),
                    name=e.get("name", "Enemy"),
                    hp=e.get("hp", 1),
                    max_hp=e.get("max_hp", e.get("hp", 1)),
                    kind=kind,
                    is_boss=bool(e.get("is_boss", False)),
                )
            )
        pickups = [ItemPickup(**p) for p in data.get("pickups", [])]
        events = [EventNode(**ev) for ev in data.get("events", [])]
        shop_pos = tuple(data["shop_pos"]) if data.get("shop_pos") else None
        exit_pos = tuple(data["exit_pos"]) if data.get("exit_pos") else None
        sector_index = int(data.get("sector_index", 1))
        sector_name = (
            data.get("sector_name")
            or ["", "GPU Graveyard", "Token Desert", "Cloud Kingdom"][min(max(sector_index, 1), 3)]
        )
        return cls(
            width=data.get("width", 20),
            height=data.get("height", 20),
            tiles=data.get("tiles", [["." for _ in range(20)] for _ in range(20)]),
            player=player,
            enemies=enemies,
            pickups=pickups,
            events=events,
            shop_pos=shop_pos,
            exit_pos=exit_pos,
            boss_alive=bool(data.get("boss_alive", True)),
            logs=list(data.get("logs", [])),
            turn=int(data.get("turn", 0)),
            score=int(data.get("score", 0)),
            rng_seed=int(data.get("rng_seed", 0)),
            game_over=bool(data.get("game_over", False)),
            victory=bool(data.get("victory", False)),
            cause=str(data.get("cause", "")),
            sector_index=sector_index,
            sector_name=sector_name,
            max_sectors=int(data.get("max_sectors", 3)),
            completed_event_ids=set(data.get("completed_event_ids", [])),
            daily_challenge=bool(data.get("daily_challenge", False)),
            ending_choice=str(data.get("ending_choice", "")),
            ending_title=str(data.get("ending_title", "")),
            achievements_unlocked=list(data.get("achievements_unlocked", [])),
        )
