from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from ..game.models import GameState

_LEGACY_CHAR_MAP = {
    "🙂": "@",
    "⬛": "#",
    "🚪": ">",
    "🏪": "$",
    "💬": "N",
    "💾": "R",
    "⚡": "C",
    "🪙": "T",
    "❤️": "H",
    "♥": "H",
    "🦠": "LS",
    "🚫": "RL",
    "💉": "PI",
    "🌀": "HB",
    "🧟": "ML",
    "👾": "CC",
    "🤖": "GO",
    "🧠": "MX",
}


def _normalize_text(text: str) -> str:
    for old, rep in _LEGACY_CHAR_MAP.items():
        if old in text:
            text = text.replace(old, rep)
    # common legacy player marker in logs/tips
    if " @" in text:
        text = text.replace(" @ ", " PL ")
    return text


def normalize_legacy_state(data: dict) -> dict:
    # tiles
    tiles = data.get("tiles")
    if isinstance(tiles, list):
        for y, row in enumerate(tiles):
            if isinstance(row, list):
                tiles[y] = [_normalize_text(str(ch)) if isinstance(ch, str) else ch for ch in row]
    # entities
    for key in ("enemies", "pickups", "events"):
        items = data.get(key)
        if isinstance(items, list):
            for it in items:
                if isinstance(it, dict) and isinstance(it.get("char"), str):
                    it["char"] = _normalize_text(it["char"])
    # logs
    logs = data.get("logs")
    if isinstance(logs, list):
        data["logs"] = [_normalize_text(str(line)) for line in logs]
    # cause/ending/title/sector name may contain legacy chars
    for k in ("cause", "ending_title", "sector_name"):
        v = data.get(k)
        if isinstance(v, str):
            data[k] = _normalize_text(v)
    return data


def default_save_path() -> Path:
    base = Path.home() / ".8_bit_human"
    base.mkdir(parents=True, exist_ok=True)
    return base / "savegame.json"


def save_game(state: GameState, path: Path | None = None) -> Path:
    p = path or default_save_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    data = state.to_dict()
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return p


def load_game(path: Path | None = None) -> Optional[GameState]:
    p = path or default_save_path()
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        data = normalize_legacy_state(data)
        return GameState.from_dict(data)
    except Exception:
        return None


def has_save(path: Path | None = None) -> bool:
    p = path or default_save_path()
    return p.exists()


def delete_save(path: Path | None = None) -> None:
    p = path or default_save_path()
    if p.exists():
        p.unlink()
