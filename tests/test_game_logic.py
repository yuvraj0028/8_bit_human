from __future__ import annotations

import random
from pathlib import Path

from eight_bit_human.game.models import EnemyKind
from eight_bit_human.game.systems import (
    apply_ending_choice,
    buy_item,
    resolve_event,
    try_move,
    wait_turn,
)
from eight_bit_human.game.world import generate_state
from eight_bit_human.save.profile import (
    daily_seed_for,
    evaluate_achievements,
    load_profile,
    make_certificate,
    record_run,
)


def test_generate_state_playable():
    state = generate_state(seed=123, width=20, height=20)
    assert state.width == 20 and state.height == 20
    assert state.player is not None
    assert state.is_walkable(state.player.x, state.player.y)
    assert state.exit_pos is not None
    assert state.shop_pos is not None
    assert len([e for e in state.enemies if e.alive]) == 4  # 3 mobs + 1 boss
    assert any(e.is_boss and e.kind == EnemyKind.CONTEXT_COLOSSUS for e in state.enemies)
    assert len(state.pickups) > 0
    assert state.sector_index == 1
    assert state.sector_name == "GPU Graveyard"


def test_move_consumes_cpu_and_bounds():
    state = generate_state(seed=1)
    rng = random.Random(0)
    start_cpu = state.player.stats.cpu
    moved = False
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        res = try_move(state, dx, dy, rng)
        if res.moved or res.ended_turn:
            moved = True
            break
    assert moved
    assert state.player.stats.cpu <= start_cpu + 3  # may regen at end of turn


def test_wait_regenerates_cpu():
    state = generate_state(seed=2)
    rng = random.Random(0)
    state.player.stats.cpu = 1
    wait_turn(state, rng)
    assert state.player.stats.cpu >= 2


def test_shop_purchase_requires_tokens_and_applies_effect():
    state = generate_state(seed=3)
    state.player.x, state.player.y = state.shop_pos
    state.player.stats.tokens = 0
    assert buy_item(state, "1") is False
    state.player.stats.tokens = 20
    before_max = state.player.stats.ram_max
    ok = buy_item(state, "1")
    assert ok is True
    assert state.player.stats.ram_max == before_max + 4
    assert state.player.stats.tokens == 8


def test_game_over_out_of_memory():
    state = generate_state(seed=4)
    rng = random.Random(0)
    state.player.stats.ram = 0
    wait_turn(state, rng)
    assert state.game_over is True
    assert state.cause == "OUT OF MEMORY"


def test_sector_progression_generation_and_bosses():
    s1 = generate_state(seed=99, sector_index=1)
    assert s1.sector_name == "GPU Graveyard"
    assert any(e.is_boss and e.kind == EnemyKind.CONTEXT_COLOSSUS for e in s1.enemies)

    s2 = generate_state(seed=99, sector_index=2, carry_state=s1)
    assert s2.sector_index == 2
    assert s2.sector_name == "Token Desert"
    assert any(e.is_boss and e.kind == EnemyKind.GPU_OVERLORD for e in s2.enemies)
    assert s2.player.stats.ram_max == s1.player.stats.ram_max
    assert len([e for e in s2.enemies if e.alive]) >= 4

    s3 = generate_state(seed=99, sector_index=3, carry_state=s2)
    assert s3.sector_index == 3
    assert s3.sector_name == "Cloud Kingdom"
    assert any(e.is_boss and e.kind == EnemyKind.MODEL_CANNOT_BE_STOPPED for e in s3.enemies)


def test_event_resolution_applies_effects():
    state = generate_state(seed=7)
    # place player on event if exists else inject event
    if not state.events:
        from eight_bit_human.game.models import EventNode

        state.events.append(
            EventNode(x=state.player.x, y=state.player.y, event_id="sam_all_tokens")
        )
    ev = state.events[0]
    state.player.x, state.player.y = ev.x, ev.y
    before_tokens = state.player.stats.tokens
    ok = resolve_event(state, ev.event_id, "1")
    assert ok is True
    assert state.player.stats.tokens >= before_tokens + 18 or ev.event_id != "sam_all_tokens"
    assert ev.event_id in state.completed_event_ids


def test_ending_choice_victory_and_profile(tmp_path: Path):
    state = generate_state(seed=11, sector_index=3)
    state.boss_alive = False
    state.ending_choice = "__PENDING__"
    # ensure survivable
    state.player.stats.ram = 10
    state.player.stats.humanity = 80
    apply_ending_choice(state, "independent")
    assert state.game_over is True
    assert state.victory is True
    assert state.cause == "INDEPENDENT HUMAN"

    prof_path = tmp_path / "profile.json"
    prof, new_achs = record_run(state, path=prof_path)
    assert prof["runs"] == 1
    assert prof["victories"] == 1
    assert prof["best_score"] >= state.score
    assert isinstance(new_achs, list)
    loaded = load_profile(prof_path)
    assert loaded["runs"] == 1

    cert = make_certificate(state, new_achs)
    assert "8-BIT HUMAN REPORT" in cert
    assert "INDEPENDENT HUMAN" in cert


def test_daily_seed_and_achievement_eval():
    from datetime import date

    s = daily_seed_for(date(2026, 11, 20))
    assert s == 20261120
    st = generate_state(seed=20261120, daily_challenge=True)
    assert st.daily_challenge is True
    assert st.player.stats.ram_max == 12
    st.victory = True
    st.player.stats.humanity = 95
    st.player.stats.tokens = 90
    achs = evaluate_achievements(st)
    assert "daily_survivor" in achs
    assert "human_after_all" in achs
    assert "token_hoarder" in achs


def test_render_map_entity_mapping_and_fallback():
    import re
    from io import StringIO

    from rich.console import Console

    from eight_bit_human.ui.render import _tile_name, render_map

    state = generate_state(seed=1, sector_index=1)
    # ensure known entities exist
    assert any(e.alive and e.is_boss for e in state.enemies)
    # compact 1-char fallback
    r1 = render_map(state, view_w=60)
    c1 = Console(file=StringIO(), force_terminal=True, width=80)
    c1.print(r1)
    txt1 = re.sub(r"\x1b\[[0-9;]*m", "", c1.file.getvalue())
    assert "P" in txt1  # player
    assert any(ch in txt1 for ch in ["B", "G", "M", "s", "r", "i", "h", "m"])
    # wide 2-char mode
    r2 = render_map(state, view_w=200)
    c2 = Console(file=StringIO(), force_terminal=True, width=220)
    c2.print(r2)
    txt2 = re.sub(r"\x1b\[[0-9;]*m", "", c2.file.getvalue())
    assert "PL" in txt2
    assert any(x in txt2 for x in ["CC", "GO", "MX", "LS", "RL", "PI", "HB", "ML"])
    # mapping covers new 2-letter codes
    assert _tile_name("CC") == "boss_colossus"
    assert _tile_name("EX", boss_alive=False) == "exit_open"
    assert _tile_name("EX", boss_alive=True) == "exit_locked"


def test_no_passive_score_or_cpu_regen_when_no_enemies():
    state = generate_state(seed=5)
    rng = random.Random(0)
    for e in state.enemies:
        e.hp = 0
    state.player.stats.cpu = 5
    score = state.score
    turn = state.turn
    wait_turn(state, rng)
    assert state.turn == turn + 1
    assert state.score == score  # no passive score when no enemies alive
    assert state.player.stats.cpu == 5  # no regen when no enemies alive


def test_legacy_save_normalization(tmp_path: Path):
    import json

    from eight_bit_human.save.savegame import load_game

    p = tmp_path / "save.json"
    state = generate_state(seed=3)
    data = state.to_dict()
    data["logs"].append("TIP: You are @ on 🚪")
    data["enemies"][0]["char"] = "👾"
    data["tiles"][0][0] = "⬛"
    p.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_game(p)
    assert loaded is not None
    assert all("@" not in line and "🚪" not in line for line in loaded.logs)
    assert loaded.enemies[0].char in {"CC", "GO", "MX", "LS", "RL", "PI", "HB", "ML", "B", "G", "M"}
