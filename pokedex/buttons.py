"""
Button input handler.

Supports two backends:
  1. RPi.GPIO hardware buttons (active-LOW with internal pull-ups)
  2. Pygame keyboard (desktop emulator)

Key mapping for emulator:
  Arrow keys  -> UP / DOWN / LEFT / RIGHT
  Enter / Z   -> A  (Accept)
  Escape / X  -> B  (Cancel)

Usage:
  buttons = Buttons()              # auto-detects
  buttons = Buttons(emulator=True) # force keyboard mode
  btn = buttons.read()             # returns Button enum or None
"""

import time
from enum import Enum, auto
import config as cfg


class Button(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()
    A = auto()
    B = auto()


class Buttons:
    def __init__(self, emulator=False):
        self._emulator = emulator
        self._gpio = None
        self._pygame = None
        self._last_press_time = 0
        self._debounce_s = cfg.DEBOUNCE_MS / 1000.0

        if not emulator:
            try:
                self._init_gpio()
            except Exception:
                print("[buttons] GPIO not available, falling back to keyboard")
                self._emulator = True

        if self._emulator:
            self._init_keyboard()

    def _init_gpio(self):
        import RPi.GPIO as GPIO
        self._gpio = GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        self._pins = {
            cfg.PIN_UP:    Button.UP,
            cfg.PIN_DOWN:  Button.DOWN,
            cfg.PIN_LEFT:  Button.LEFT,
            cfg.PIN_RIGHT: Button.RIGHT,
            cfg.PIN_A:     Button.A,
            cfg.PIN_B:     Button.B,
        }
        for pin in self._pins:
            GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    def _init_keyboard(self):
        import pygame
        self._pygame = pygame

    def read(self):
        """Return a Button if pressed (debounced), else None."""
        now = time.time()
        if now - self._last_press_time < self._debounce_s:
            return None

        btn = self._read_raw()
        if btn is not None:
            self._last_press_time = now
        return btn

    def _read_raw(self):
        if not self._emulator:
            return self._read_gpio()
        return self._read_keyboard()

    def _read_gpio(self):
        for pin, btn in self._pins.items():
            if self._gpio.input(pin) == self._gpio.LOW:
                return btn
        return None

    def _read_keyboard(self):
        pg = self._pygame
        for event in pg.event.get():
            if event.type == pg.QUIT:
                raise SystemExit
            if event.type == pg.KEYDOWN:
                mapping = {
                    pg.K_UP:     Button.UP,
                    pg.K_DOWN:   Button.DOWN,
                    pg.K_LEFT:   Button.LEFT,
                    pg.K_RIGHT:  Button.RIGHT,
                    pg.K_RETURN: Button.A,
                    pg.K_z:      Button.A,
                    pg.K_ESCAPE: Button.B,
                    pg.K_x:      Button.B,
                }
                if event.key in mapping:
                    return mapping[event.key]
        return None

    def cleanup(self):
        if self._gpio:
            self._gpio.cleanup()
