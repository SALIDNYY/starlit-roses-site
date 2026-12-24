import base64
import io
import math
import os
import random

import pygame

FONT_PATH = "/home/pyodide/NotoSansSC-Regular.otf"
TEXT_CN = "我的乖乖 Gui gui❤️"
TEXT_RU = "Моей родной Gui gui ❤️"
FRAMES = 36


def _init_display():
    pygame.init()


def _load_font(size: int, bold: bool = False):
    if os.path.isfile(FONT_PATH):
        try:
            return pygame.font.Font(FONT_PATH, size)
        except Exception:
            pass
    for name in ("notosanssc", "notosanscjk", "microsoftyahei", "simhei", "sans"):
        try:
            matched = pygame.font.match_font(name, bold=bold)
            if matched:
                return pygame.font.Font(matched, size)
        except Exception:
            continue
    return pygame.font.Font(None, size)


def _ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _draw_glow_circle(surface, color, center, radius, alpha=255):
    if radius <= 0:
        return
    size = int(radius * 2)
    if size <= 2:
        return
    temp = pygame.Surface((size, size), pygame.SRCALPHA)
    for i in range(4, 0, -1):
        r = max(1, int(radius * i / 4))
        a = int(alpha * (0.2 if i > 1 else 0.7))
        c = (*color[:3], min(255, a))
        pygame.draw.circle(temp, c, (int(radius), int(radius)), r)
    surface.blit(temp, (int(center[0] - radius), int(center[1] - radius)))


def _draw_rose(surface, cx, cy, radius, palette, openness: float):
    scale = _ease(openness)
    if scale <= 0.01:
        return
    petals = 5
    for layer in range(4, 0, -1):
        r = radius * (layer / 4.0) * (0.45 + 0.55 * scale)
        color = palette[layer % len(palette)]
        _draw_glow_circle(surface, color, (cx, cy), r, int(180 * scale))
        for k in range(petals + layer):
            angle = 2 * math.pi * k / (petals + layer) + layer * 0.7
            spread = r * (0.25 + 0.25 * scale)
            px = cx + math.cos(angle) * spread
            py = cy + math.sin(angle) * spread
            pygame.draw.circle(surface, color[:3], (int(px), int(py)), max(1, int(r * 0.42 * scale)))
    if scale > 0.35:
        pygame.draw.circle(surface, (255, 225, 190), (int(cx), int(cy)), max(2, int(radius * 0.16 * scale)))


def _draw_leaf(surface, cx, cy, size, angle, grow: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    ex = cx + math.cos(angle) * size * g
    ey = cy + math.sin(angle) * size * g
    pygame.draw.line(surface, (40, 110, 65), (cx, cy), (ex, ey), max(1, int(size * 0.18 * g)))


def _draw_ribbon(surface, cx, cy, grow: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    w1 = int(70 * g)
    w2 = int(135 * g)
    pygame.draw.polygon(surface, (225, 160, 115), [
        (cx - w1, cy - 12 * g), (cx - w2, cy - 35 * g),
        (cx - int(110 * g), cy + 40 * g), (cx - 20 * g, cy + 18 * g)
    ])
    pygame.draw.polygon(surface, (225, 160, 115), [
        (cx + w1, cy - 12 * g), (cx + w2, cy - 30 * g),
        (cx + int(115 * g), cy + 45 * g), (cx + 25 * g, cy + 18 * g)
    ])
    pygame.draw.circle(surface, (255, 220, 180), (cx, cy), max(2, int(18 * g)))


def _render_frame(width: int, height: int, progress: float, rng_seed: int) -> str:
    rng = random.Random(rng_seed)
    surface = pygame.Surface((width, height), pygame.SRCALPHA)

    # фон
    for y in range(height):
        t = y / height
        c = (int(12 + 14 * (1 - t)), int(8 + 8 * (1 - t)), int(18 + 14 * (1 - t)))
        pygame.draw.line(surface, c, (0, y), (width, y))

    # звёзды мерцают с фазой
    phase = progress * math.pi * 2
    for i in range(70):
        sx = rng.randint(0, width)
        sy = rng.randint(0, int(height * 0.7))
        base = 140 + 80 * math.sin(phase + i)
        b = int(max(90, min(255, base + rng.randint(-30, 30))))
        r = rng.choice((1, 1, 1, 2))
        pygame.draw.circle(surface, (b, int(b * 0.92), int(b * 0.8)), (sx, sy), r)

    cx, cy = width // 2, int(height * 0.56)

    # стебли появляются в первой трети
    stem_p = _ease(progress / 0.35)
    stem_color = (45, 95, 60)
    for dx, dy in ((-60, -90), (60, -90), (-20, -130), (25, -125), (0, -150)):
        ex = cx + dx * stem_p
        ey = int(height * 0.72) + (cy + dy - int(height * 0.72)) * stem_p
        pygame.draw.line(surface, stem_color, (cx, int(height * 0.72)), (ex, ey), 4)

    # листья — 0.15..0.55
    leaf_p = (progress - 0.15) / 0.40
    for dx, dy, ang in ((-85, -40, 2.6), (85, -30, 0.5), (-45, -110, 2.2), (55, -100, 0.9)):
        _draw_leaf(surface, cx + dx, cy + dy, 45, ang, leaf_p)

    # розы — 0.30..0.85
    rose_p = (progress - 0.30) / 0.55
    palettes = [
        ((255, 150, 120), (235, 100, 80), (255, 205, 170), (190, 65, 50)),
        ((255, 225, 195), (235, 185, 155), (255, 245, 225), (200, 140, 110)),
        ((255, 175, 135), (230, 130, 95), (255, 215, 180), (185, 80, 55)),
        ((245, 155, 175), (215, 110, 135), (255, 210, 210), (165, 60, 85)),
    ]
    roses = [
        (cx - 65, cy - 95, 68, palettes[0]),
        (cx + 65, cy - 110, 76, palettes[1]),
        (cx - 55, cy + 10, 65, palettes[2]),
        (cx + 70, cy + 15, 62, palettes[3]),
    ]
    for rx, ry, rad, pal in roses:
        _draw_rose(surface, rx, ry, rad, pal, rose_p)

    # бутоны — 0.50..0.90
    bud_p = (progress - 0.50) / 0.40
    for bx, by in ((cx - 105, cy - 150), (cx + 110, cy - 135), (cx, cy - 45)):
        _draw_rose(surface, bx, by, 28, palettes[0], bud_p)

    # лента — 0.65..0.95
    ribbon_p = (progress - 0.65) / 0.30
    _draw_ribbon(surface, cx, int(height * 0.72), ribbon_p)

    # надписи — 0.75..1.0
    text_p = _ease((progress - 0.75) / 0.25)
    if text_p > 0.01:
        f_cn = _load_font(max(16, width // 20), bold=True)
        f_ru = _load_font(max(12, width // 32))
        text_cn = f_cn.render(TEXT_CN, True, (255, 214, 165))
        rect_cn = text_cn.get_rect(center=(width // 2, int(height * 0.91)))
        shadow = f_cn.render(TEXT_CN, True, (0, 0, 0))
        shadow.set_alpha(int(255 * text_p))
        text_cn.set_alpha(int(255 * text_p))
        surface.blit(shadow, rect_cn.move(2, 2))
        surface.blit(text_cn, rect_cn)

        text_ru = f_ru.render(TEXT_RU, True, (190, 175, 170))
        text_ru.set_alpha(int(255 * text_p))
        rect_ru = text_ru.get_rect(center=(width // 2, int(height * 0.955)))
        surface.blit(text_ru, rect_ru)

    buf = io.BytesIO()
    pygame.image.save(surface, buf, "frame.png")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("ascii")


def render_frames(width: int = 540, height: int = 960) -> list[str]:
    _init_display()
    frames = []
    for i in range(FRAMES):
        p = i / (FRAMES - 1)
        frames.append(_render_frame(width, height, p, 47 + i))
    return frames
