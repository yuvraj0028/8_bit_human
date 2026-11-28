from __future__ import annotations

import random
from datetime import date

from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen, Screen
from textual.widgets import Button, Footer, Header, Static

from .game.systems import (
    ENDINGS,
    EVENTS,
    SHOP_ITEMS,
    apply_ending_choice,
    buy_item,
    can_open_shop,
    interactable_event,
    resolve_event,
    try_move,
    use_scan,
    wait_turn,
)
from .game.world import generate_state
from .save.profile import (
    ACHIEVEMENT_LABELS,
    daily_seed_for,
    load_profile,
    make_certificate,
    record_run,
)
from .save.savegame import delete_save, has_save, load_game, save_game
from .ui.render import (
    render_context,
    render_inspect,
    render_log,
    render_map,
    render_stats,
)


class HelpScreen(Screen):
    BINDINGS = [Binding("escape", "app.pop_screen", "Back"), Binding("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        text = (
            "8-BIT HUMAN - How to Play\n\n"
            "You are 'PL' (the player) in a hostile AI world. "
            "RAM is your life.\n"
            "Goal: survive 3 sectors, defeat each sector boss, "
            "reach 'EX' (exit), and choose an ending.\n\n"
            "CONTROLS\n"
            "  Move: Arrow keys / WASD / hjkl\n"
            "  Wait (recover more CPU): . or Space\n"
            "  Interact (shop SH, encounter NP, final ending on EX): "
            "e or Enter\n"
            "  Inspect any map tile: x  (move cursor, press x/Esc to exit)\n"
            "  Scan nearby (if you have charges): v\n"
            "  Save run: Ctrl+S   Help: ?   Menu: q or Esc\n\n"
            "HOW IT WORKS\n"
            "  - RAM = life (0 = OUT OF MEMORY). CPU = action points for "
            "move/attack. Humanity 0 = assimilated.\n"
            "  - Move into an enemy to attack it (costs CPU). "
            "Enemies can hit back or drain resources.\n"
            "  - Walk onto RM/CP/TK/HU tiles to collect "
            "RAM/CPU/Tokens/Humanity loot.\n"
            "  - Stand on 'SH' and press 'e' to buy upgrades. "
            "Stand on 'NP' and press 'e' for events/choices.\n"
            "  - Defeat the boss, then go to 'EX' to advance "
            "(or choose ending in final sector).\n\n"
            "MAP SYMBOLS\n"
            "  PL You   Wall(color)   Floor(color)   SH Shop   NP Encounter   EX Exit\n"
            "  RM RAM   CP CPU        TK Tokens      HU Humanity\n"
            "  LS/RL/PI/HB/ML enemies   CC/GO/MX bosses\n\n"
            "Use the in-game INFO panel and Inspect mode ('x') whenever you're unsure."
        )
        yield Header(show_clock=False)
        yield Container(Static(text, id="help_text"), id="help_wrap")
        yield Footer()


class ShopScreen(ModalScreen[bool]):
    BINDINGS = [Binding("escape", "cancel", "Close"), Binding("q", "cancel", "Close")]

    def __init__(self, state) -> None:
        super().__init__()
        self.state = state

    def compose(self) -> ComposeResult:
        yield Container(
            Static(self._shop_text(), id="shop_text"),
            Horizontal(
                Button("1", id="buy_1"),
                Button("2", id="buy_2"),
                Button("3", id="buy_3"),
                Button("4", id="buy_4"),
                Button("5", id="buy_5"),
                Button("Close", id="close_shop"),
                id="shop_buttons",
            ),
            id="shop_dialog",
        )

    def _shop_text(self) -> str:
        lines = ["UPGRADE KIOSK (spend tokens)\n"]
        for k, item in sorted(SHOP_ITEMS.items()):
            lines.append(f"[{k}] {item['name']} - {item['cost']} tokens")
        lines.append("\nEsc/q: close")
        lines.append(f"\nYour tokens: {self.state.player.stats.tokens}")
        return "\n".join(lines)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid.startswith("buy_"):
            choice = bid.split("_", 1)[1]
            buy_item(self.state, choice)
            self.query_one("#shop_text", Static).update(self._shop_text())
        elif bid == "close_shop":
            self.dismiss(True)

    def action_cancel(self) -> None:
        self.dismiss(False)


class EventScreen(ModalScreen[str | None]):
    BINDINGS = [Binding("escape", "cancel", "Leave"), Binding("q", "cancel", "Leave")]

    def __init__(self, event_id: str) -> None:
        super().__init__()
        self.event_id = event_id
        self.event_def = EVENTS[event_id]

    def compose(self) -> ComposeResult:
        lines = [f"{self.event_def['title']}\n", self.event_def["text"], ""]
        for k, choice in self.event_def["choices"].items():
            lines.append(f"[{k}] {choice['label']}")
        lines.append("\n[Esc/q] Walk away for now")
        buttons = [Button(k, id=f"ev_{k}") for k in sorted(self.event_def["choices"].keys())]
        buttons.append(Button("Leave", id="ev_leave"))
        yield Container(
            Static("\n".join(lines), id="event_text"),
            Horizontal(*buttons, id="event_buttons"),
            id="event_dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid.startswith("ev_"):
            key = bid.split("_", 1)[1]
            if key == "leave":
                self.dismiss(None)
            else:
                self.dismiss(key)

    def action_cancel(self) -> None:
        self.dismiss(None)


class EndingChoiceScreen(ModalScreen[str | None]):
    BINDINGS = [Binding("escape", "cancel", "Back", show=False)]

    def compose(self) -> ComposeResult:
        mapping = {"1": "independent", "2": "open_source", "3": "corporate", "4": "singularity"}
        lines = [
            "FINAL UPLINK: Choose humanity's path\n",
            "The last boss is down. How do you end this run?\n",
        ]
        for k in ["1", "2", "3", "4"]:
            e = ENDINGS[mapping[k]]
            lines.append(f"[{k}] {e['title']} - {e['desc']}")
        buttons = [Button(k, id=f"end_{k}") for k in ["1", "2", "3", "4"]]
        yield Container(
            Static("\n".join(lines), id="ending_text"),
            Horizontal(*buttons, id="ending_buttons"),
            id="ending_dialog",
        )
        self._mapping = mapping

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid.startswith("end_"):
            k = bid.split("_", 1)[1]
            self.dismiss(self._mapping.get(k))

    def action_cancel(self) -> None:
        self.dismiss(None)


class GameOverScreen(Screen):
    BINDINGS = [
        Binding("n", "new_game", "New Run"),
        Binding("d", "daily", "Daily"),
        Binding("m", "menu", "Menu"),
        Binding("q", "quit", "Quit"),
        Binding("enter", "menu", "Menu"),
    ]

    def __init__(
        self, state, certificate: str = "", new_achievements: list[str] | None = None
    ) -> None:
        super().__init__()
        self.state = state
        self.certificate = certificate
        self.new_achievements = new_achievements or []

    def compose(self) -> ComposeResult:
        s = self.state
        t = Text()
        if s.victory:
            t.append("          VICTORY\n", style="bold green")
            t.append("   Extraction complete — you survived.\n\n", style="green")
        else:
            t.append("          ✖  HUMANITY LOST  ✖\n", style="bold red")
            cause = s.cause or "The run has ended."
            t.append(f"   {cause}\n\n", style="red")

        t.append(self.certificate + "\n\n")

        t.append("  WHAT HAPPENED (recent log)\n", style="bold cyan")
        t.append("  " + "─" * 40 + "\n", style="cyan")
        log_tail = render_log(s, lines=5).plain
        if log_tail.strip():
            for line in log_tail.splitlines():
                t.append(f"  {line}\n")
        else:
            t.append("  No events recorded.\n")
        t.append("\n")

        t.append("  CHOOSE YOUR NEXT ACTION\n", style="bold")
        t.append("  " + "─" * 40 + "\n", style="dim")
        t.append("  [n] ", style="bold cyan")
        t.append("New Run")
        t.append("      [d] ", style="bold cyan")
        t.append("Daily Challenge\n")
        t.append("  [m] ", style="bold cyan")
        t.append("Main Menu")
        t.append("    [q] ", style="bold cyan")
        t.append("Quit\n")

        yield Header(show_clock=False)
        yield Container(Static(t, id="gameover_text"), id="gameover_wrap")
        yield Footer()

    def action_new_game(self) -> None:
        self.app.start_new_game()

    def action_daily(self) -> None:
        self.app.start_daily_game()

    def action_menu(self) -> None:
        self.app.switch_screen(TitleScreen())

    def action_quit(self) -> None:
        self.app.exit()


class ProfileScreen(Screen):
    BINDINGS = [Binding("escape", "back", "Back"), Binding("q", "back", "Back")]

    def compose(self) -> ComposeResult:
        prof = load_profile()
        endings = prof.get("endings", {}) or {}
        achs = prof.get("achievements", {}) or {}
        last_daily = prof.get("last_daily_date", "-") or "-"
        if isinstance(last_daily, str) and "-" in last_daily and len(last_daily) >= 10:
            try:
                y, m, d = last_daily[:10].split("-")
                last_daily = f"{d}/{m}/{y}"
            except Exception:
                pass
        lines = [
            "PROFILE / LOCAL RECORDS\n",
            f"Runs: {prof.get('runs', 0)}  Victories: {prof.get('victories', 0)} "
            f"Deaths: {prof.get('deaths', 0)}",
            f"Best score: {prof.get('best_score', 0)} "
            f"Best victory: {prof.get('best_victory_score', 0)}",
            f"Last daily: {last_daily}  Daily best: {prof.get('last_daily_score', 0)}",
            "\nEndings:",
        ]
        if endings:
            for k, v in sorted(endings.items()):
                title = ENDINGS.get(k, {}).get("title", k)
                lines.append(f"- {title}: {v}")
        else:
            lines.append("- None yet")
        lines.append("\nAchievements:")
        if achs:
            for k, v in sorted(achs.items()):
                label = ACHIEVEMENT_LABELS.get(k, k)
                lines.append(f"- {label} (x{v})")
        else:
            lines.append("- None yet")
        lines.append("\n[Esc/q] Back")
        yield Header(show_clock=False)
        yield Container(Static("\n".join(lines), id="profile_text"), id="profile_wrap")
        yield Footer()

    def action_back(self) -> None:
        self.app.pop_screen()


class GameScreen(Screen):
    BINDINGS = [
        Binding("up", "move_up", "Up", show=False, priority=True),
        Binding("down", "move_down", "Down", show=False, priority=True),
        Binding("left", "move_left", "Left", show=False, priority=True),
        Binding("right", "move_right", "Right", show=False, priority=True),
        Binding("w", "move_up", "Up", show=False, priority=True),
        Binding("s", "move_down", "Down", show=False, priority=True),
        Binding("a", "move_left", "Left", show=False, priority=True),
        Binding("d", "move_right", "Right", show=False, priority=True),
        Binding("k", "move_up", "Up", show=False, priority=True),
        Binding("j", "move_down", "Down", show=False, priority=True),
        Binding("h", "move_left", "Left", show=False, priority=True),
        Binding("l", "move_right", "Right", show=False, priority=True),
        Binding(".", "wait", "Wait"),
        Binding("space", "wait", "Wait", show=False),
        Binding("e", "interact", "Interact"),
        Binding("enter", "interact", "Interact", show=False),
        Binding("v", "scan", "Scan"),
        Binding("x", "inspect", "Inspect"),
        Binding("question_mark", "help", "Help"),
        Binding("ctrl+s", "save", "Save"),
        Binding("escape", "menu", "Menu"),
        Binding("q", "menu", "Menu"),
    ]

    def __init__(self, state) -> None:
        super().__init__()
        self.state = state
        self.rng = random.Random(state.rng_seed + state.turn * 17 + state.sector_index)
        self._run_recorded = False
        self.look_mode = False
        self.cursor = (state.player.x, state.player.y)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="game_root"):
            yield Static(render_stats(self.state), id="stats")
            with Horizontal(id="main_row"):
                yield Static(render_map(self.state), id="map")
                with VerticalScroll(id="info"):
                    yield Static(render_context(self.state), id="info_content")
            yield Static(render_log(self.state, lines=8), id="log")
        yield Footer()

    def on_mount(self) -> None:
        try:
            self.query_one("#stats", Static).border_title = " STATUS "
            self.query_one("#map", Static).border_title = " MAP "
            info = self.query_one("#info", VerticalScroll)
            info.border_title = " INFO / GUIDE "
            info.can_focus = False
            self.query_one("#log", Static).border_title = " LOG "
        except Exception:
            pass
        self.refresh_ui()
        self.call_after_refresh(self.refresh_ui)
        self._maybe_finish_run()

    def on_resize(self, event) -> None:
        self.refresh_ui()

    def refresh_ui(self) -> None:
        if not self.is_mounted:
            return
        cursor = self.cursor if self.look_mode else None
        px, py = self.state.player.x, self.state.player.y
        try:
            info_panel = self.query_one("#info", VerticalScroll)
            if self.look_mode:
                cx, cy = self.cursor
                info_panel.border_title = " INSPECT MODE (x/Esc to exit) "
                self.query_one("#map", Static).border_title = f" MAP - cursor {cx},{cy} "
            else:
                info_panel.border_title = " INFO / GUIDE "
                self.query_one(
                    "#map", Static
                ).border_title = f" MAP - {self.state.sector_name}  [PL {px},{py}] "
            self.query_one("#log", Static).border_title = " LOG "
            self.query_one("#stats", Static).border_title = " STATUS "
        except Exception:
            pass

        map_w, map_h = None, None
        try:
            map_widget = self.query_one("#map", Static)
            cr = map_widget.content_region
            if cr.width > 0 and cr.height > 0:
                map_w, map_h = cr.width, cr.height
        except Exception:
            pass

        self.query_one("#stats", Static).update(render_stats(self.state))
        self.query_one("#map", Static).update(
            render_map(self.state, cursor=cursor, view_w=map_w, view_h=map_h)
        )
        try:
            if self.look_mode:
                self.query_one("#info_content", Static).update(
                    render_inspect(self.state, self.cursor[0], self.cursor[1])
                )
            else:
                self.query_one("#info_content", Static).update(render_context(self.state))
        except Exception:
            pass
        self.query_one("#log", Static).update(render_log(self.state, lines=8))

    def _record_and_game_over(self) -> None:
        if self._run_recorded:
            return
        self._run_recorded = True
        try:
            _, new_achs = record_run(self.state)
        except Exception:
            new_achs = []
        try:
            cert = make_certificate(self.state, new_achs)
        except Exception:
            cert = ""
        try:
            delete_save()
        except Exception:
            pass
        self.app.push_screen(
            GameOverScreen(self.state, certificate=cert, new_achievements=new_achs)
        )

    def _maybe_finish_run(self) -> None:
        self.refresh_ui()
        if self.state.game_over or self.state.victory:
            self._record_and_game_over()

    def _handle_post_action(self, res) -> None:
        self.cursor = (self.state.player.x, self.state.player.y)
        self.refresh_ui()
        if getattr(res, "needs_ending_choice", False) and self.state.ending_choice == "__PENDING__":

            def on_end(choice: str | None) -> None:
                if choice:
                    apply_ending_choice(self.state, choice)
                else:
                    self.state.log(
                        "SYSTEM: Ending choice required. Interact on extraction (EX) to choose."
                    )
                self._maybe_finish_run()

            self.app.push_screen(EndingChoiceScreen(), on_end)
            return
        self._maybe_finish_run()

    def _move_cursor(self, dx: int, dy: int) -> None:
        cx, cy = self.cursor
        nx, ny = cx + dx, cy + dy
        if self.state.in_bounds(nx, ny):
            self.cursor = (nx, ny)
        self.refresh_ui()

    def _do_move(self, dx: int, dy: int) -> None:
        if self.look_mode:
            self._move_cursor(dx, dy)
            return
        res = try_move(self.state, dx, dy, self.rng)
        self._handle_post_action(res)

    def action_move_up(self) -> None:
        self._do_move(0, -1)

    def action_move_down(self) -> None:
        self._do_move(0, 1)

    def action_move_left(self) -> None:
        self._do_move(-1, 0)

    def action_move_right(self) -> None:
        self._do_move(1, 0)

    def action_wait(self) -> None:
        if self.look_mode:
            self.state.log("LOOK: exit inspect mode (x/Esc) to act.")
            self.refresh_ui()
            return
        res = wait_turn(self.state, self.rng)
        self._handle_post_action(res)

    def action_interact(self) -> None:
        if self.look_mode:
            self.state.log("LOOK: exit inspect mode (x/Esc) to interact.")
            self.refresh_ui()
            return
        if (
            self.state.exit_pos == (self.state.player.x, self.state.player.y)
            and not self.state.boss_alive
            and self.state.sector_index >= self.state.max_sectors
            and self.state.ending_choice == "__PENDING__"
        ):

            def on_end(choice: str | None) -> None:
                if choice:
                    apply_ending_choice(self.state, choice)
                else:
                    self.state.log(
                        "SYSTEM: Ending choice required. Interact on extraction (EX) to choose."
                    )
                self._maybe_finish_run()

            self.app.push_screen(EndingChoiceScreen(), on_end)
            return

        ev_id = interactable_event(self.state)
        if ev_id:

            def on_event(choice: str | None) -> None:
                if choice:
                    resolve_event(self.state, ev_id, choice)
                else:
                    self.state.log("You step away from the signal. It hums patiently.")
                self.refresh_ui()
                if self.state.game_over:
                    self._record_and_game_over()

            self.app.push_screen(EventScreen(ev_id), on_event)
            return
        if can_open_shop(self.state):

            def on_close(_=None):
                self.refresh_ui()

            self.app.push_screen(ShopScreen(self.state), on_close)
            return
        self.state.log("Nothing to interact with here. Move onto SH, NP, or open EX to interact.")
        self.refresh_ui()

    def action_scan(self) -> None:
        if self.look_mode:
            self.state.log("LOOK: exit inspect mode (x/Esc) to scan.")
            self.refresh_ui()
            return
        use_scan(self.state)
        self.refresh_ui()
        if self.state.game_over:
            self._record_and_game_over()

    def action_inspect(self) -> None:
        if self.look_mode:
            self.look_mode = False
            self.cursor = (self.state.player.x, self.state.player.y)
            self.state.log("LOOK: inspect mode off.")
        else:
            self.look_mode = True
            self.cursor = (self.state.player.x, self.state.player.y)
            self.state.log("LOOK: inspect mode on. Move cursor to examine tiles, x/Esc to exit.")
        self.refresh_ui()

    def action_help(self) -> None:
        self.app.push_screen(HelpScreen())

    def action_save(self) -> None:
        try:
            path = save_game(self.state)
            self.state.log(f"SYSTEM: Game saved ({path}).")
        except Exception as e:
            self.state.log(f"SYSTEM: Save failed ({e}).")
        self.refresh_ui()

    def action_menu(self) -> None:
        if self.look_mode:
            self.look_mode = False
            self.cursor = (self.state.player.x, self.state.player.y)
            self.state.log("LOOK: inspect mode off.")
            self.refresh_ui()
            return
        if not self.state.game_over and not self.state.victory:
            try:
                save_game(self.state)
            except Exception:
                pass
        self.app.switch_screen(TitleScreen())


class TitleScreen(Screen):
    BINDINGS = [
        Binding("n", "new_game", "New Run"),
        Binding("c", "continue_game", "Continue"),
        Binding("d", "daily_game", "Daily"),
        Binding("p", "profile", "Profile"),
        Binding("h", "help", "Help"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        has = has_save()
        prof = load_profile()
        cont_label = "Continue saved run" if has else "No saved run found"
        daily_date = date.today().strftime("%d/%m/%Y")
        runs = int(prof.get("runs", 0) or 0)

        if has:
            recommended = "c"
            start_hint = "Resume your last run — your progress is waiting."
        elif runs == 0:
            recommended = "h"
            start_hint = "New here? Start with Help to learn the basics, then jump in."
        else:
            recommended = "n"
            start_hint = "Ready for another attempt? Begin a fresh run."

        t = Text()
        t.append("        8 - B I T   H U M A N\n", style="bold cyan")
        t.append("   ╔══════════════════════════════════════╗\n", style="cyan")
        t.append("   ║   RAM IS THE LAST HUMAN RESOURCE     ║\n", style="bold")
        t.append("   ╚══════════════════════════════════════╝\n", style="cyan")
        t.append("  Survive the AI memory apocalypse.\n", style="italic")
        t.append("  Keep your ", style="italic")
        t.append("RAM", style="bold green italic")
        t.append(" — and your ", style="italic")
        t.append("Humanity", style="bold magenta italic")
        t.append(" — alive.\n\n", style="italic")

        t.append("  HOW TO WIN\n", style="bold green")
        t.append("  • ", style="green")
        t.append("You are ")
        t.append("PL", style="bold cyan")
        t.append(". Explore 3 hostile sectors.\n")
        t.append("  • ", style="green")
        t.append("Defeat each sector boss, then reach ")
        t.append("EX", style="bold green")
        t.append(" to advance.\n")
        t.append("  • ", style="green")
        t.append("In the final sector, choose humanity's path.\n")
        t.append("  • ", style="green")
        t.append("If ")
        t.append("RAM", style="green")
        t.append(" or ")
        t.append("Humanity", style="magenta")
        t.append(" reaches 0, the run is over.\n\n")

        t.append("  START HERE\n", style="bold yellow")
        t.append(f"  {start_hint}\n\n")

        t.append("  MAIN MENU", style="bold")
        t.append("  (-> suggested)\n", style="dim")

        def menu_line(key: str, label: str, desc: str, rec: bool = False) -> None:
            mark = "->" if rec else "  "
            t.append(f"  {mark} ", style="bold yellow" if rec else "")
            t.append(f"[{key}]", style="bold cyan" if rec else "cyan")
            t.append(f"  {label:<18}", style="bold" if rec else "")
            t.append(f" {desc}\n")

        menu_line("n", "New Run", "Begin a fresh survival run", rec=(recommended == "n"))
        menu_line("c", "Continue", cont_label, rec=(recommended == "c"))
        menu_line("d", "Daily Challenge", f"Same seed for everyone ({daily_date})")
        menu_line("p", "Profile", "Records, endings & achievements")
        menu_line("h", "Help / How to Play", "Controls, symbols & tips", rec=(recommended == "h"))
        menu_line("q", "Quit", "Exit the game")
        t.append("\n")

        t.append("  QUICK CONTROLS\n", style="bold")
        t.append("  Move  ", style="cyan")
        t.append("Arrows / WASD / hjkl")
        t.append("     Wait  ", style="cyan")
        t.append(". / Space\n")
        t.append("  Act   ", style="cyan")
        t.append("e / Enter")
        t.append("               Inspect  ", style="cyan")
        t.append("x\n")
        t.append("  Scan  ", style="cyan")
        t.append("v")
        t.append("                       Help  ", style="cyan")
        t.append("?\n")
        t.append("  Save  ", style="cyan")
        t.append("Ctrl+S")
        t.append("                  Menu  ", style="cyan")
        t.append("q / Esc\n\n")

        t.append("  RECORD  ", style="bold")
        t.append(f"Best {prof.get('best_score', 0)}", style="cyan")
        t.append("   ·   ")
        t.append(f"Victories {prof.get('victories', 0)}", style="green")
        t.append("   ·   ")
        t.append(f"Runs {runs}\n")

        yield Header(show_clock=False)
        yield Container(Static(t, id="title_art"), id="title_wrap")
        yield Footer()

    def action_new_game(self) -> None:
        self.app.start_new_game()

    def action_continue_game(self) -> None:
        self.app.continue_game()

    def action_daily_game(self) -> None:
        self.app.start_daily_game()

    def action_profile(self) -> None:
        self.app.push_screen(ProfileScreen())

    def action_help(self) -> None:
        self.app.push_screen(HelpScreen())

    def action_quit(self) -> None:
        self.app.exit()


class EightBitHumanApp(App):
    TITLE = "8-BIT HUMAN"
    SUB_TITLE = "RAM is the last human resource"
    CSS = """
    Screen { align: center middle; }
    #title_wrap, #help_wrap, #gameover_wrap, #profile_wrap {
        width: 100%; max-width: 124; height: auto; border: round $primary; padding: 1 2;
    }
    #title_wrap {
        width: auto;
        min-width: 70;
        max-width: 100;
        padding: 1 4;
    }
    #gameover_wrap {
        width: auto;
        min-width: 64;
        max-width: 100;
        padding: 1 2;
    }
    #shop_dialog, #event_dialog, #ending_dialog {
        width: 96; max-width: 124; height: auto; border: round $accent; padding: 1 2;
    }
    #shop_buttons, #event_buttons, #ending_buttons { height: auto; margin-top: 1; }
    #game_root { height: 100%; width: 100%; padding: 0 1; }
    #stats {
        height: auto; min-height: 5; max-height: 7;
        border: round $primary; padding: 0 1;
    }
    #main_row { height: 1fr; min-height: 24; }
    #map {
        width: 3fr; min-width: 86; height: 100%;
        border: round $secondary; padding: 0 1; overflow: hidden;
        content-align: center middle;
    }
    #info {
        width: 3fr; min-width: 38; max-width: 56; height: 100%;
        border: round $secondary; padding: 0 1; overflow: auto;
    }
    #log {
        height: 8; min-height: 6; max-height: 10;
        border: round $primary; padding: 0 1;
    }
    #help_text, #shop_text, #gameover_text, #title_art, #event_text,
    #ending_text, #profile_text, #info_content { height: auto; }
    #title_art, #gameover_text { width: auto; }
    """

    BINDINGS = [Binding("ctrl+c", "quit", "Quit", show=False, priority=True)]

    def on_mount(self) -> None:
        self.push_screen(TitleScreen())

    def start_new_game(self) -> None:
        state = generate_state(
            seed=random.randint(0, 2**31 - 1), sector_index=1, daily_challenge=False
        )
        self.switch_screen(GameScreen(state))

    def start_daily_game(self) -> None:
        seed = daily_seed_for(date.today())
        state = generate_state(seed=seed, sector_index=1, daily_challenge=True)
        self.switch_screen(GameScreen(state))

    def continue_game(self) -> None:
        state = load_game()
        if state is None:
            self.notify("No valid save found.", severity="warning")
            self.switch_screen(TitleScreen())
            return
        self.switch_screen(GameScreen(state))


def main() -> int:
    app = EightBitHumanApp()
    app.run()
    return 0
