"""
Sprite loader and procedural generator.

Looks for PNG files in  data/sprites/<id>.png  (e.g. 001.png).
If no file is found, generates a unique symmetrical pixel-art icon
seeded by the Pokemon's id and colored by its primary type.

All sprites are returned as 32x32 PIL Images (RGB).
"""

import os
import random
from PIL import Image, ImageDraw
import config as cfg

SPRITE_DIR = os.path.join(os.path.dirname(__file__), "data", "sprites")
SPRITE_SIZE = 32
_cache = {}


def get_sprite(pokemon_id: int, primary_type: str) -> Image.Image:
    """Return a 32x32 sprite for the given Pokemon."""
    if pokemon_id in _cache:
        return _cache[pokemon_id]

    img = _load_file(pokemon_id)
    if img is None:
        img = _generate(pokemon_id, primary_type)

    _cache[pokemon_id] = img
    return img


def _load_file(pokemon_id: int) -> Image.Image | None:
    """Try loading  data/sprites/001.png  etc."""
    filename = f"{pokemon_id:03d}.png"
    path = os.path.join(SPRITE_DIR, filename)
    if os.path.isfile(path):
        img = Image.open(path).convert("RGB")
        return img.resize((SPRITE_SIZE, SPRITE_SIZE), Image.NEAREST)
    return None


def _generate(pokemon_id: int, primary_type: str) -> Image.Image:
    """Generate a unique symmetrical pixel icon from the Pokemon's id."""
    rng = random.Random(pokemon_id * 7 + 3)

    fg = cfg.TYPE_COLORS.get(primary_type, (168, 168, 120))
    # create a lighter and darker shade
    fg_light = tuple(min(255, c + 60) for c in fg)
    fg_dark = tuple(max(0, c - 60) for c in fg)
    bg = cfg.COLOR_BG

    # work on a 7x7 grid (left half + center column), mirror for 13x13
    grid_h = 9
    half_w = 5  # columns 0..4 on left, mirrored to right, col 4 is center

    cells = {}
    for y in range(grid_h):
        for x in range(half_w):
            # higher chance of fill near center, less at edges
            dist = abs(x - half_w + 1) + abs(y - grid_h // 2)
            chance = max(0.15, 0.75 - dist * 0.07)
            filled = rng.random() < chance
            shade = rng.choice([fg, fg, fg_light, fg_dark]) if filled else bg
            cells[(x, y)] = shade

    # build the full symmetric grid
    full_w = half_w * 2 - 1
    pixel_grid = {}
    for y in range(grid_h):
        for x in range(half_w):
            color = cells[(x, y)]
            pixel_grid[(x, y)] = color
            pixel_grid[(full_w - 1 - x, y)] = color

    # render to image
    img = Image.new("RGB", (SPRITE_SIZE, SPRITE_SIZE), bg)
    draw = ImageDraw.Draw(img)

    # calculate cell size and offset to center
    cell_w = SPRITE_SIZE // full_w
    cell_h = SPRITE_SIZE // grid_h
    off_x = (SPRITE_SIZE - cell_w * full_w) // 2
    off_y = (SPRITE_SIZE - cell_h * grid_h) // 2

    for (x, y), color in pixel_grid.items():
        if color != bg:
            rx = off_x + x * cell_w
            ry = off_y + y * cell_h
            draw.rectangle([rx, ry, rx + cell_w - 1, ry + cell_h - 1], fill=color)

    return img


def clear_cache():
    _cache.clear()
