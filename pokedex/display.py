"""
Display driver abstraction.

Supports two backends:
  1. ST7735 hardware (Raspberry Pi + SparkFun 1.44" TFT)
  2. Pygame emulator (desktop testing)

Usage:
  display = Display()          # auto-detects Pi hardware
  display = Display(emulator=True)  # force emulator
  display.show(pil_image)
  display.clear()
  display.shutdown()
"""

from PIL import Image
import config as cfg


class Display:
    def __init__(self, emulator=False):
        self.width = cfg.DISPLAY_WIDTH
        self.height = cfg.DISPLAY_HEIGHT
        self._emulator = emulator
        self._device = None
        self._pygame = None
        self._screen = None

        if not emulator:
            try:
                self._init_hardware()
            except Exception:
                print("[display] ST7735 not available, falling back to emulator")
                self._emulator = True

        if self._emulator:
            self._init_emulator()

    # ---- hardware (Pi) ----
    def _init_hardware(self):
        import ST7735
        self._device = ST7735.ST7735(
            port=cfg.DISPLAY_SPI_PORT,
            cs=cfg.DISPLAY_SPI_CS,
            dc=cfg.DISPLAY_DC_PIN,
            rst=cfg.DISPLAY_RST_PIN,
            backlight=cfg.DISPLAY_BL_PIN,
            width=self.width,
            height=self.height,
            rotation=cfg.DISPLAY_ROTATION,
            spi_speed_hz=cfg.DISPLAY_SPI_SPEED_HZ,
        )

    # ---- emulator (desktop) ----
    def _init_emulator(self):
        import pygame
        self._pygame = pygame
        pygame.init()
        scaled = self.width * cfg.EMULATOR_SCALE
        self._screen = pygame.display.set_mode((scaled, scaled))
        pygame.display.set_caption("Pokedex Emulator")

    # ---- public API ----
    def show(self, image: Image.Image):
        """Display a PIL Image (must be DISPLAY_WIDTH x DISPLAY_HEIGHT, RGB)."""
        if image.size != (self.width, self.height):
            image = image.resize((self.width, self.height))
        if image.mode != "RGB":
            image = image.convert("RGB")

        if not self._emulator:
            self._device.display(image)
        else:
            scaled = image.resize(
                (self.width * cfg.EMULATOR_SCALE, self.height * cfg.EMULATOR_SCALE),
                Image.NEAREST,
            )
            raw = scaled.tobytes()
            surf = self._pygame.image.fromstring(raw, scaled.size, "RGB")
            self._screen.blit(surf, (0, 0))
            self._pygame.display.flip()

    def clear(self):
        black = Image.new("RGB", (self.width, self.height), (0, 0, 0))
        self.show(black)

    def shutdown(self):
        if self._emulator and self._pygame:
            self._pygame.quit()

    @property
    def is_emulator(self):
        return self._emulator
