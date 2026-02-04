"""
Pokedex Hardware Configuration
==============================
Pin mappings for SparkFun components on Raspberry Pi.

Display: SparkFun 1.44" TFT LCD (128x128, ST7735 driver)
         Connected via SPI0

Wiring Guide:
  Display        Pi GPIO
  -------        -------
  VCC     ->     3.3V (Pin 1)
  GND     ->     GND  (Pin 6)
  MOSI    ->     GPIO 10 / SPI0_MOSI (Pin 19)
  SCLK    ->     GPIO 11 / SPI0_SCLK (Pin 23)
  CS      ->     GPIO 8  / SPI0_CE0  (Pin 24)
  DC      ->     GPIO 25 (Pin 22)
  RST     ->     GPIO 24 (Pin 18)
  BL      ->     GPIO 18 (Pin 12)

Buttons (active LOW, using internal pull-ups):
  Button         Pi GPIO
  ------         -------
  UP      ->     GPIO 5  (Pin 29)
  DOWN    ->     GPIO 6  (Pin 31)
  LEFT    ->     GPIO 13 (Pin 33)
  RIGHT   ->     GPIO 19 (Pin 35)
  A (OK)  ->     GPIO 26 (Pin 37)
  B (ESC) ->     GPIO 16 (Pin 36)

  Each button connects its GPIO pin to GND when pressed.
"""

# --- Display ---
DISPLAY_WIDTH = 128
DISPLAY_HEIGHT = 128
DISPLAY_SPI_PORT = 0
DISPLAY_SPI_CS = 0
DISPLAY_DC_PIN = 25
DISPLAY_RST_PIN = 24
DISPLAY_BL_PIN = 18
DISPLAY_ROTATION = 0
DISPLAY_SPI_SPEED_HZ = 16_000_000

# --- Buttons (BCM numbering) ---
PIN_UP = 5
PIN_DOWN = 6
PIN_LEFT = 13
PIN_RIGHT = 19
PIN_A = 26      # Accept / OK
PIN_B = 16      # Cancel / Back

DEBOUNCE_MS = 180   # button debounce in milliseconds

# --- Emulator (desktop testing without Pi hardware) ---
EMULATOR_SCALE = 4          # window = 128 * 4 = 512px
EMULATOR_FPS = 20

# --- UI Color Palette (R, G, B) ---
COLOR_BG = (16, 16, 24)
COLOR_HEADER = (192, 8, 8)
COLOR_HEADER_TEXT = (255, 255, 255)
COLOR_TEXT = (248, 248, 248)
COLOR_TEXT_DIM = (144, 144, 160)
COLOR_HIGHLIGHT_BG = (56, 56, 96)
COLOR_HIGHLIGHT_TEXT = (255, 224, 64)
COLOR_BORDER = (80, 80, 112)
COLOR_FOOTER_BG = (32, 32, 48)
COLOR_STAT_BAR_BG = (48, 48, 64)
COLOR_POKEBALL_RED = (208, 32, 32)
COLOR_POKEBALL_WHITE = (240, 240, 240)
COLOR_POKEBALL_BLACK = (24, 24, 24)

# --- Pokemon type colors ---
TYPE_COLORS = {
    "Normal":   (168, 168, 120),
    "Fire":     (240, 128, 48),
    "Water":    (104, 144, 240),
    "Grass":    (120, 200, 80),
    "Electric": (248, 208, 48),
    "Ice":      (152, 216, 216),
    "Fighting": (192, 48, 40),
    "Poison":   (160, 64, 160),
    "Ground":   (224, 192, 104),
    "Flying":   (168, 144, 240),
    "Psychic":  (248, 88, 136),
    "Bug":      (168, 184, 32),
    "Rock":     (184, 160, 56),
    "Ghost":    (112, 88, 152),
    "Dragon":   (112, 56, 248),
}
