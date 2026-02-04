"""
UI renderer for the 128x128 Pokedex screen.

Screens:
  splash  - boot animation with Poke Ball
  list    - scrollable Pokemon list
  detail  - sprite, name, number, types
  stats   - base stat bar chart
  info    - height, weight, description
"""

from PIL import Image, ImageDraw, ImageFont
import config as cfg
import sprites

# Try to load a small TrueType font; fall back to default bitmap font.
_font = None
_font_sm = None

def _load_fonts():
    global _font, _font_sm
    if _font is not None:
        return
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/freefont/FreeMono.ttf",
    ]
    for path in candidates:
        try:
            _font = ImageFont.truetype(path, 10)
            _font_sm = ImageFont.truetype(path, 8)
            return
        except (IOError, OSError):
            continue
    _font = ImageFont.load_default()
    _font_sm = _font

_load_fonts()

W = cfg.DISPLAY_WIDTH
H = cfg.DISPLAY_HEIGHT
HEADER_H = 14
FOOTER_H = 12
BODY_H = H - HEADER_H - FOOTER_H
ITEM_H = 14
VISIBLE_ITEMS = BODY_H // ITEM_H


# ---------- helpers ----------

def _new_frame():
    return Image.new("RGB", (W, H), cfg.COLOR_BG)

def _draw_header(draw, text):
    draw.rectangle([0, 0, W, HEADER_H - 1], fill=cfg.COLOR_HEADER)
    draw.text((3, 1), text, fill=cfg.COLOR_HEADER_TEXT, font=_font)

def _draw_footer(draw, text):
    y = H - FOOTER_H
    draw.rectangle([0, y, W, H], fill=cfg.COLOR_FOOTER_BG)
    draw.text((3, y + 1), text, fill=cfg.COLOR_TEXT_DIM, font=_font_sm)


# ---------- splash screen ----------

def render_splash():
    """Render the boot splash screen with a Poke Ball."""
    img = _new_frame()
    draw = ImageDraw.Draw(img)

    cx, cy = W // 2, H // 2 - 8
    r = 28

    # top half (red)
    draw.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360,
                  fill=cfg.COLOR_POKEBALL_RED, outline=cfg.COLOR_POKEBALL_BLACK)
    # bottom half (white)
    draw.pieslice([cx - r, cy - r, cx + r, cy + r], 0, 180,
                  fill=cfg.COLOR_POKEBALL_WHITE, outline=cfg.COLOR_POKEBALL_BLACK)
    # center band
    draw.rectangle([cx - r, cy - 3, cx + r, cy + 3], fill=cfg.COLOR_POKEBALL_BLACK)
    # center button
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=cfg.COLOR_POKEBALL_BLACK)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=cfg.COLOR_POKEBALL_WHITE)

    # title
    title = "POKEDEX"
    tw = draw.textlength(title, font=_font) if hasattr(draw, 'textlength') else len(title) * 7
    draw.text(((W - tw) // 2, cy + r + 10), title, fill=cfg.COLOR_TEXT, font=_font)

    # subtitle
    sub = "Press A to start"
    sw = draw.textlength(sub, font=_font_sm) if hasattr(draw, 'textlength') else len(sub) * 5
    draw.text(((W - sw) // 2, cy + r + 24), sub, fill=cfg.COLOR_TEXT_DIM, font=_font_sm)

    return img


# ---------- list screen ----------

def render_list(pokemon_list, cursor, scroll):
    """Render the scrollable Pokemon list.

    Args:
        pokemon_list: full list of pokemon dicts
        cursor: index of highlighted entry (0-based into full list)
        scroll: index of topmost visible entry
    """
    img = _new_frame()
    draw = ImageDraw.Draw(img)
    _draw_header(draw, "POKEDEX")

    # draw visible items
    for i in range(VISIBLE_ITEMS):
        idx = scroll + i
        if idx >= len(pokemon_list):
            break
        pkmn = pokemon_list[idx]
        y = HEADER_H + i * ITEM_H
        selected = (idx == cursor)

        if selected:
            draw.rectangle([0, y, W, y + ITEM_H - 1], fill=cfg.COLOR_HIGHLIGHT_BG)

        label = f"#{pkmn['id']:03d} {pkmn['name'].upper()}"
        color = cfg.COLOR_HIGHLIGHT_TEXT if selected else cfg.COLOR_TEXT
        prefix = "\u25b6 " if selected else "  "
        draw.text((2, y + 1), prefix + label, fill=color, font=_font_sm)

    # scroll indicators
    if scroll > 0:
        draw.text((W - 10, HEADER_H), "\u25b2", fill=cfg.COLOR_TEXT_DIM, font=_font_sm)
    if scroll + VISIBLE_ITEMS < len(pokemon_list):
        draw.text((W - 10, H - FOOTER_H - 12), "\u25bc", fill=cfg.COLOR_TEXT_DIM, font=_font_sm)

    _draw_footer(draw, "A:Sel  \u25b2\u25bc:Nav")
    return img


# ---------- detail screen ----------

def render_detail(pkmn):
    """Render Pokemon detail view: sprite + name + types."""
    img = _new_frame()
    draw = ImageDraw.Draw(img)

    header = f"#{pkmn['id']:03d} {pkmn['name'].upper()}"
    _draw_header(draw, header)

    # sprite
    sprite = sprites.get_sprite(pkmn["id"], pkmn["types"][0])
    # scale sprite to 48x48 for display
    big_sprite = sprite.resize((48, 48), Image.NEAREST)
    img.paste(big_sprite, ((W - 48) // 2, HEADER_H + 4))

    # types
    ty = HEADER_H + 56
    type_str = " / ".join(t.upper() for t in pkmn["types"])
    tw = draw.textlength(type_str, font=_font_sm) if hasattr(draw, 'textlength') else len(type_str) * 5
    draw.text(((W - tw) // 2, ty), type_str, fill=_type_color(pkmn["types"][0]), font=_font_sm)

    # height / weight
    hw_y = ty + 14
    draw.text((6, hw_y), f"HT: {pkmn['height']}", fill=cfg.COLOR_TEXT_DIM, font=_font_sm)
    draw.text((6, hw_y + 12), f"WT: {pkmn['weight']}", fill=cfg.COLOR_TEXT_DIM, font=_font_sm)

    _draw_footer(draw, "\u25c4\u25ba:Prev/Next \u25bc:Stats")
    return img


# ---------- stats screen ----------

def render_stats(pkmn):
    """Render base stats as horizontal bar chart."""
    img = _new_frame()
    draw = ImageDraw.Draw(img)

    header = f"#{pkmn['id']:03d} STATS"
    _draw_header(draw, header)

    stats = pkmn["stats"]
    labels = [("HP", "hp"), ("ATK", "atk"), ("DEF", "def"),
              ("SPA", "spa"), ("SPD", "spd"), ("SPE", "spe")]

    bar_x = 30
    bar_max_w = W - bar_x - 28
    y_start = HEADER_H + 6
    row_h = 14

    total = 0
    for i, (label, key) in enumerate(labels):
        val = stats[key]
        total += val
        y = y_start + i * row_h

        # label
        draw.text((3, y + 1), label, fill=cfg.COLOR_TEXT_DIM, font=_font_sm)

        # bar background
        draw.rectangle([bar_x, y + 1, bar_x + bar_max_w, y + 9],
                       fill=cfg.COLOR_STAT_BAR_BG)

        # bar fill (max stat ~255 for scaling)
        fill_w = max(1, int(val / 255 * bar_max_w))
        color = _stat_color(val)
        draw.rectangle([bar_x, y + 1, bar_x + fill_w, y + 9], fill=color)

        # value
        draw.text((bar_x + bar_max_w + 3, y + 1), str(val),
                  fill=cfg.COLOR_TEXT, font=_font_sm)

    # total
    ty = y_start + len(labels) * row_h + 4
    draw.text((3, ty), f"TOTAL: {total}", fill=cfg.COLOR_HIGHLIGHT_TEXT, font=_font_sm)

    _draw_footer(draw, "\u25c4\u25ba:Prev/Next \u25bc:Info")
    return img


# ---------- info / description screen ----------

def render_info(pkmn):
    """Render Pokemon description text."""
    img = _new_frame()
    draw = ImageDraw.Draw(img)

    header = f"#{pkmn['id']:03d} INFO"
    _draw_header(draw, header)

    desc = pkmn.get("desc", "No data available.")
    _draw_wrapped_text(draw, desc, 4, HEADER_H + 4, W - 8, cfg.COLOR_TEXT, _font_sm)

    _draw_footer(draw, "B:Back  \u25b2:Stats")
    return img


# ---------- text wrapping ----------

def _draw_wrapped_text(draw, text, x, y, max_width, color, font):
    """Word-wrap text into the given width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        tw = draw.textlength(test, font=font) if hasattr(draw, 'textlength') else len(test) * 5
        if tw <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_h = 11
    for i, line in enumerate(lines):
        ly = y + i * line_h
        if ly + line_h > H - FOOTER_H:
            break
        draw.text((x, ly), line, fill=color, font=font)


# ---------- color helpers ----------

def _type_color(type_name):
    return cfg.TYPE_COLORS.get(type_name, cfg.COLOR_TEXT)

def _stat_color(value):
    if value >= 150:
        return (0, 255, 128)
    if value >= 100:
        return (80, 200, 80)
    if value >= 60:
        return (248, 208, 48)
    return (240, 128, 48)
