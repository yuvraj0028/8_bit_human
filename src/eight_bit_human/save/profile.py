from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from ..game.models import GameState


def profile_path() -> Path:
    base = Path.home() / ".8_bit_human"
    base.mkdir(parents=True, exist_ok=True)
    return base / "profile.json"


def load_profile(path: Path | None = None) -> dict[str, Any]:
    p = path or profile_path()
    if not p.exists():
        return {
            "runs": 0,
            "victories": 0,
            "deaths": 0,
            "best_score": 0,
            "best_victory_score": 0,
            "endings": {},
            "achievements": {},
            "last_daily_date": "",
            "last_daily_score": 0,
        }
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("bad profile")
        return data
    except Exception:
        return {
            "runs": 0,
            "victories": 0,
            "deaths": 0,
            "best_score": 0,
            "best_victory_score": 0,
            "endings": {},
            "achievements": {},
            "last_daily_date": "",
            "last_daily_score": 0,
        }


def save_profile(profile: dict[str, Any], path: Path | None = None) -> Path:
    p = path or profile_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    return p


def daily_seed_for(today: date | None = None) -> int:
    d = today or date.today()
    # stable per-day seed
    return int(d.strftime("%Y%m%d"))


def evaluate_achievements(state: GameState) -> list[str]:
    unlocked: list[str] = []
    have = set(state.achievements_unlocked)
    s = state.player.stats

    def add(key: str, cond: bool) -> None:
        if cond and key not in have:
            unlocked.append(key)
            have.add(key)

    add("first_bloodless_budget", state.victory and s.ram >= s.ram_max)
    add("token_hoarder", s.tokens >= 80)
    add("human_after_all", s.humanity >= 90)
    add("open_weights_friend", "open_weight" in state.completed_event_ids)
    add("premium_customer", "sam_all_tokens" in state.completed_event_ids)
    add("boss_rush", state.sector_index >= 3 and not state.boss_alive)
    add("daily_survivor", state.daily_challenge and state.victory)
    add("out_of_memory", state.cause == "OUT OF MEMORY")
    return unlocked


ACHIEVEMENT_LABELS = {
    "first_bloodless_budget": "Full RAM Extract - won with RAM at max",
    "token_hoarder": "Token Hoarder - held 80+ tokens",
    "human_after_all": "Human After All - ended with 90%+ humanity",
    "open_weights_friend": "Open Weights Friend - aided the commons",
    "premium_customer": "Premium Customer - bought into the upsell",
    "boss_rush": "Boss Rush - cleared all sector bosses",
    "daily_survivor": "Daily Survivor - beat a daily challenge",
    "out_of_memory": "Out of Memory - classic developer ending",
}


def record_run(state: GameState, path: Path | None = None) -> tuple[dict[str, Any], list[str]]:
    profile = load_profile(path)
    new_achs = evaluate_achievements(state)
    # update state and profile
    for a in new_achs:
        if a not in state.achievements_unlocked:
            state.achievements_unlocked.append(a)

    profile["runs"] = int(profile.get("runs", 0)) + 1
    if state.victory:
        profile["victories"] = int(profile.get("victories", 0)) + 1
        profile["best_victory_score"] = max(int(profile.get("best_victory_score", 0)), state.score)
    else:
        profile["deaths"] = int(profile.get("deaths", 0)) + 1
    profile["best_score"] = max(int(profile.get("best_score", 0)), state.score)

    endings = dict(profile.get("endings", {}))
    if state.victory and state.ending_choice:
        endings[state.ending_choice] = int(endings.get(state.ending_choice, 0)) + 1
    profile["endings"] = endings

    achs = dict(profile.get("achievements", {}))
    for a in state.achievements_unlocked:
        achs[a] = int(achs.get(a, 0)) + 1
    profile["achievements"] = achs

    if state.daily_challenge:
        today = date.today().strftime("%d/%m/%Y")
        profile["last_daily_date"] = today
        profile["last_daily_score"] = max(int(profile.get("last_daily_score", 0)), state.score)

    save_profile(profile, path)
    return profile, new_achs


def make_certificate(state: GameState, new_achievements: list[str] | None = None) -> str:
    result = "VICTORY" if state.victory else "HUMANITY LOST"
    outcome = (
        "Extraction successful — you made it out alive."
        if state.victory
        else "Process terminated — the system won this time."
    )
    cause = state.cause or ("SURVIVED" if state.victory else "UNKNOWN")
    ending = state.ending_title or ("Survival" if state.victory else "-")
    achs = new_achievements or []
    ach_labels = (
        [ACHIEVEMENT_LABELS.get(a, a) for a in achs] if achs else ["None unlocked this run"]
    )
    ram = f"{state.player.stats.ram}/{state.player.stats.ram_max}"
    cpu = f"{state.player.stats.cpu}/{state.player.stats.cpu_max}"
    hum = f"{state.player.stats.humanity}%"
    tokens = str(state.player.stats.tokens)
    sector = f"{state.sector_index}/{state.max_sectors} - {state.sector_name}"
    daily = "Yes (Daily Challenge)" if state.daily_challenge else "No"

    W = 56

    def top() -> str:
        return "╔" + "═" * (W + 2) + "╗"

    def mid() -> str:
        return "╠" + "═" * (W + 2) + "╣"

    def thin() -> str:
        return "╟" + "─" * (W + 2) + "╢"

    def bot() -> str:
        return "╚" + "═" * (W + 2) + "╝"

    def row(text: str = "") -> str:
        if len(text) > W:
            text = text[: W - 1] + "…"
        return f"║ {text:<{W}} ║"

    def section(title: str) -> None:
        lines.append(thin())
        lines.append(row(f"▌ {title}"))

    def kv(label: str, value: str) -> None:
        left = f"  {label:<16}"
        avail = W - len(left)
        val = str(value)
        if len(val) > avail:
            val = val[: max(0, avail - 1)] + "…"
        lines.append(row(left + val))

    lines: list[str] = []
    lines.append(top())
    lines.append(row("8-BIT HUMAN REPORT".center(W)))
    lines.append(row("END-OF-RUN SUMMARY".center(W)))
    lines.append(row(outcome.center(W)))
    lines.append(mid())

    section("OUTCOME")
    kv("Result", result)
    kv("Cause / Ending", cause)
    kv("Chosen Path", ending)
    kv("Daily Run", daily)

    section("PERFORMANCE")
    kv("Final Score", str(state.score))
    kv("Turns Survived", str(state.turn))
    kv("Sector Reached", sector)
    kv("Run Seed", str(state.rng_seed))

    section("FINAL RESOURCES")
    kv("RAM (life)", ram)
    kv("CPU (actions)", cpu)
    kv("Tokens", tokens)
    kv("Humanity", hum)

    section("ACHIEVEMENTS UNLOCKED")
    for label in ach_labels:
        prefix = "  • "
        avail = W - len(prefix)
        text = label
        first = True
        while text:
            chunk = text[:avail]
            text = text[avail:]
            lines.append(row((prefix if first else "    ") + chunk))
            first = False

    lines.append(bot())
    return "\n".join(lines)
