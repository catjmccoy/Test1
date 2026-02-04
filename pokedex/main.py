#!/usr/bin/env python3
"""
Pokedex  -  Handheld Pokemon encyclopedia for Raspberry Pi.

Hardware:
  - SparkFun 1.44" TFT LCD (128x128, ST7735)
  - 6 tactile buttons (UP, DOWN, LEFT, RIGHT, A, B)

Run on Pi:        python3 main.py
Run on desktop:   python3 main.py --emulator

Controls:
  List screen:
    UP / DOWN   - scroll through Pokemon
    A           - view selected Pokemon
  Detail screen:
    LEFT / RIGHT - previous / next Pokemon
    DOWN         - cycle to stats -> info -> detail
    UP           - cycle to info -> stats -> detail
    B            - back to list
"""

import sys
import os
import json
import time

# Ensure the pokedex package directory is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config as cfg
from display import Display
from buttons import Buttons, Button
import ui


# ---------- data loading ----------

def load_pokemon():
    data_path = os.path.join(os.path.dirname(__file__), "data", "pokemon.json")
    with open(data_path, "r") as f:
        return json.load(f)


# ---------- application ----------

class Pokedex:
    SCREEN_SPLASH = "splash"
    SCREEN_LIST = "list"
    SCREEN_DETAIL = "detail"
    SCREEN_STATS = "stats"
    SCREEN_INFO = "info"

    def __init__(self, emulator=False):
        self.display = Display(emulator=emulator)
        self.buttons = Buttons(emulator=emulator)
        self.pokemon = load_pokemon()
        self.screen = self.SCREEN_SPLASH
        self.cursor = 0       # highlighted index in the full list
        self.scroll = 0       # top visible index in list view
        self.current_id = 1   # 1-based Pokemon id for detail views
        self.running = True

    # ---- main loop ----

    def run(self):
        try:
            self._render()
            while self.running:
                btn = self.buttons.read()
                if btn is not None:
                    self._handle_input(btn)
                    self._render()
                time.sleep(1 / cfg.EMULATOR_FPS)
        except (KeyboardInterrupt, SystemExit):
            pass
        finally:
            self.display.shutdown()
            self.buttons.cleanup()

    # ---- input handling ----

    def _handle_input(self, btn):
        handler = {
            self.SCREEN_SPLASH: self._input_splash,
            self.SCREEN_LIST:   self._input_list,
            self.SCREEN_DETAIL: self._input_detail,
            self.SCREEN_STATS:  self._input_detail,
            self.SCREEN_INFO:   self._input_detail,
        }.get(self.screen)
        if handler:
            handler(btn)

    def _input_splash(self, btn):
        if btn == Button.A:
            self.screen = self.SCREEN_LIST

    def _input_list(self, btn):
        total = len(self.pokemon)
        if btn == Button.UP:
            self.cursor = max(0, self.cursor - 1)
        elif btn == Button.DOWN:
            self.cursor = min(total - 1, self.cursor + 1)
        elif btn == Button.LEFT:
            self.cursor = max(0, self.cursor - ui.VISIBLE_ITEMS)
        elif btn == Button.RIGHT:
            self.cursor = min(total - 1, self.cursor + ui.VISIBLE_ITEMS)
        elif btn == Button.A:
            self.current_id = self.pokemon[self.cursor]["id"]
            self.screen = self.SCREEN_DETAIL

        # keep cursor visible
        if self.cursor < self.scroll:
            self.scroll = self.cursor
        elif self.cursor >= self.scroll + ui.VISIBLE_ITEMS:
            self.scroll = self.cursor - ui.VISIBLE_ITEMS + 1

    def _input_detail(self, btn):
        cycle = [self.SCREEN_DETAIL, self.SCREEN_STATS, self.SCREEN_INFO]
        idx = cycle.index(self.screen) if self.screen in cycle else 0

        if btn == Button.DOWN:
            self.screen = cycle[(idx + 1) % len(cycle)]
        elif btn == Button.UP:
            self.screen = cycle[(idx - 1) % len(cycle)]
        elif btn == Button.LEFT:
            self.current_id = max(1, self.current_id - 1)
        elif btn == Button.RIGHT:
            self.current_id = min(len(self.pokemon), self.current_id + 1)
        elif btn == Button.B:
            self.screen = self.SCREEN_LIST

    # ---- rendering ----

    def _render(self):
        pkmn = self._current_pokemon()
        frame = {
            self.SCREEN_SPLASH: lambda: ui.render_splash(),
            self.SCREEN_LIST:   lambda: ui.render_list(self.pokemon, self.cursor, self.scroll),
            self.SCREEN_DETAIL: lambda: ui.render_detail(pkmn),
            self.SCREEN_STATS:  lambda: ui.render_stats(pkmn),
            self.SCREEN_INFO:   lambda: ui.render_info(pkmn),
        }[self.screen]()
        self.display.show(frame)

    def _current_pokemon(self):
        for p in self.pokemon:
            if p["id"] == self.current_id:
                return p
        return self.pokemon[0]


# ---------- entry point ----------

def main():
    emulator = "--emulator" in sys.argv or "-e" in sys.argv
    print("=== POKEDEX ===")
    if emulator:
        print("Running in EMULATOR mode (pygame window)")
        print("  Arrow keys = navigate  |  Enter/Z = A  |  Esc/X = B")
    else:
        print("Running in HARDWARE mode (ST7735 + GPIO)")
    print()

    dex = Pokedex(emulator=emulator)
    dex.run()


if __name__ == "__main__":
    main()
