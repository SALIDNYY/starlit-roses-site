import base64
import io
import math
import os
import random

import pygame

FONT_PATH = "/home/pyodide/NotoSansSC-Regular.otf"
TEXT_CN = "我的乖乖 Gui gui❤️"
TEXT_RU = "Моей родной Gui gui ❤️"

# 60 кадров — плавно, но не слишком долго
FRAMES = 60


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
    """Плавное появление: ease-out cubic + ease-in-out."""
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def _ease_io(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _lerp(a, b, t):
    return a + (b - a) * t


def _soft_glow(surface, color, center, radius, alpha=255):
    """Мягкий светящийся круг через несколько полупрозрачных слоёв."""
    if radius <= 0.5:
        return
    r = int(radius)
    size = r * 2 + 2
    temp = pygame.Surface((size, size), pygame.SRCALPHA)
    layers = 6
    for i in range(layers, 0, -1):
        rr = max(1, int(r * i / layers))
        a = int(alpha * (0.10 if i > 2 else 0.22))
        pygame.draw.circle(temp, (*color[:3], min(255, a)), (r + 1, r + 1), rr)
    surface.blit(temp, (int(center[0] - r - 1), int(center[1] - r - 1)))


def _petal(surface, cx, cy, r, angle, width_ratio, color_core, color_edge):
    """Мягкий лепесток: вытянутый эллипс, повёрнутый по углу."""
    pts = []
    steps = 18
    for i in range(steps):
        t = i / steps * math.pi * 2
        # форма лепестка
        rr = r * (0.55 + 0.45 * math.sin(t * 2) * 0.4 + 0.25 * math.cos(t))
        x = math.cos(t) * rr
        y = math.sin(t) * rr * width_ratio
        ca, sa = math.cos(angle), math.sin(angle)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    # градиент от края к центру
    pygame.draw.polygon(surface, color_edge, pts)
    inner = [(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55) for x, y in pts]
    pygame.draw.polygon(surface, color_core, inner)


def _draw_rose(surface, cx, cy, radius, palette, openness: float, phase: float):
    """Роза с несколькими слоями лепестков, раскрывающихся от центра."""
    scale = _ease(openness)
    if scale <= 0.01:
        return

    c_edge, c_mid, c_core, c_dark = palette

    # мягкое свечение вокруг
    _soft_glow(surface, c_mid, (cx, cy), radius * (0.9 + 0.5 * scale), int(90 * scale))

    layers = [
        (1.0, 9, 0.20, c_dark, c_edge, 0.62),
        (0.78, 8, 0.18, c_edge, c_mid, 0.72),
        (0.56, 7, 0.16, c_mid, c_core, 0.82),
        (0.34, 5, 0.14, c_core, c_core, 0.92),
    ]
    for li, (rr, count, wratio, col_a, col_b, speed) in enumerate(layers):
        p = max(0.0, min(1.0, (openness - li * 0.10) / (1.0 - li * 0.10)))
        ls = _ease(p)
        if ls <= 0.01:
            continue
        radius_l = radius * rr * (0.55 + 0.55 * ls)
        for k in range(count):
            ang = 2 * math.pi * k / count + phase * (0.6 + li * 0.2) + li * 0.5
            # лепесток от центра к краю
            px = cx + math.cos(ang) * radius_l * 0.45
            py = cy + math.sin(ang) * radius_l * 0.45
            petal_r = radius_l * (0.55 + 0.10 * math.sin(phase * 2 + k))
            _petal(surface, px, py, petal_r, ang, wratio, col_b, col_a)

    # блик в центре
    if scale > 0.35:
        _soft_glow(surface, (255, 236, 210), (cx, cy), radius * 0.16 * scale, 230)


def _draw_leaf(surface, cx, cy, size, angle, grow: float, curve: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    length = size * g
    ca, sa = math.cos(angle), math.sin(angle)
    nx, ny = -sa, ca
    # кончик листа с изгибом
    tip_x = cx + ca * length + nx * curve * length * 0.35
    tip_y = cy + sa * length + ny * curve * length * 0.35
    mid_x = cx + ca * length * 0.5 + nx * curve * length * 0.15
    mid_y = cy + sa * length * 0.5 + ny * curve * length * 0.15
    pts = [
        (cx, cy),
        (mid_x + nx * length * 0.16, mid_y + ny * length * 0.16),
        (tip_x, tip_y),
        (mid_x - nx * length * 0.16, mid_y - ny * length * 0.16),
    ]
    pygame.draw.polygon(surface, (32, 86, 58), pts)
    pts_hi = [(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in pts]
    pygame.draw.polygon(surface, (58, 128, 80), pts_hi)
    # прожилка
    pygame.draw.line(surface, (86, 160, 100), (cx, cy), (tip_x, tip_y), max(1, int(size * 0.05 * g)))


def _draw_stem(surface, x0, y0, x1, y1, width, grow: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    ex = _lerp(x0, x1, g)
    ey = _lerp(y0, y1, g)
    # мягкая тень
    pygame.draw.line(surface, (18, 40, 24), (x0 + 2, y0 + 2), (ex + 2, ey + 2), width)
    pygame.draw.line(surface, (36, 92, 58), (x0, y0), (ex, ey), width)
    pygame.draw.line(surface, (90, 150, 90), (x0 - 1, y0), (ex - 1, ey), max(1, width // 3))


def _draw_ribbon(surface, cx, cy, grow: float, sway: float):
    g = _ease(grow)
    if g <= 0.01:
        return

    def bezier(p0, p1, p2, steps=20):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((x, y))
        return pts

    sway_x = math.sin(sway * 3) * 4 * g
    # левое крыло
    left = bezier((cx, cy), (cx - 50 * g, cy - 30 * g + sway_x), (cx - 105 * g, cy + 10 * g))
    pygame.draw.lines(surface, (210, 145, 100), False, left, max(2, int(11 * g)))
    pygame.draw.lines(surface, (245, 195, 145), False, left, max(1, int(4 * g)))
    # правое крыло
    right = bezier((cx, cy), (cx + 55 * g, cy - 30 * g - sway_x), (cx + 112 * g, cy + 12 * g))
    pygame.draw.lines(surface, (210, 145, 100), False, right, max(2, int(11 * g)))
    pygame.draw.lines(surface, (245, 195, 145), False, right, max(1, int(4 * g)))
    # хвосты
    tail_l = bezier((cx - 4, cy + 4), (cx - 30 * g, cy + 40 * g), (cx - 68 * g, cy + 96 * g))
    pygame.draw.lines(surface, (196, 132, 88), False, tail_l, max(2, int(9 * g)))
    pygame.draw.lines(surface, (238, 184, 136), False, tail_l, max(1, int(3 * g)))
    tail_r = bezier((cx + 4, cy + 4), (cx + 32 * g, cy + 44 * g), (cx + 74 * g, cy + 102 * g))
    pygame.draw.lines(surface, (196, 132, 88), False, tail_r, max(2, int(9 * g)))
    pygame.draw.lines(surface, (238, 184, 136), False, tail_r, max(1, int(3 * g)))
    # узел
    _soft_glow(surface, (255, 220, 170), (cx, cy), 22 * g, 160)
    pygame.draw.circle(surface, (236, 170, 120), (int(cx), int(cy)), max(2, int(14 * g)))
    pygame.draw.circle(surface, (255, 225, 180), (int(cx), int(cy)), max(1, int(9 * g)))


def _draw_star(surface, x, y, size, bright, twinkle: float):
    a = int(max(0, min(255, bright * twinkle)))
    if a <= 4:
        return
    # крест-блик
    s = size * 2.5
    pygame.draw.line(surface, (255, 240, 220, a), (x - s, y), (x + s, y), 1)
    pygame.draw.line(surface, (255, 240, 220, a), (x, y - s), (x, y + s), 1)
    _soft_glow(surface, (255, 244, 226), (x, y), size * 2.2, int(a * 0.8))
    pygame.draw.circle(surface, (255, 252, 244), (int(x), int(y)), max(1, int(size * 0.55)))


def _render_frame(width: int, height: int, progress: float) -> str:
    rng = random.Random(47)
    surface = pygame.Surface((width, height), pygame.SRCALPHA)

    # Тёмный градиентный фон с лёгким свечением снизу
    for y in range(height):
        t = y / height
        r = int(_lerp(10, 22, t))
        g = int(_lerp(8, 12, t))
        b = int(_lerp(18, 30, t))
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))

    # Тёплое пятно снизу (от букета)
    _soft_glow(surface, (255, 160, 120), (width // 2, int(height * 0.7)), width * 0.55, int(60 * _ease(progress)))

    # Звёзды (мерцают медленно)
    tw = 0.6 + 0.4 * math.sin(progress * math.pi * 2)
    for i in range(70):
        sx = rng.randint(0, width)
        sy = rng.randint(0, int(height * 0.72))
        base = 120 + rng.randint(0, 130)
        _draw_star(surface, sx, sy, rng.choice((0.7, 1.0, 1.2, 1.6)), base, tw * (0.5 + 0.5 * rng.random()))

    # Особые крупные звёзды
    for _ in range(10):
        sx = rng.randint(20, width - 20)
        sy = rng.randint(20, int(height * 0.6))
        _draw_star(surface, sx, sy, 2.2, 230, tw)

    cx, cy = width // 2, int(height * 0.56)

    # --- этапы анимации ---
    stem_p = (progress - 0.00) / 0.30
    leaf_p = (progress - 0.12) / 0.35
    rose_p = (progress - 0.28) / 0.55
    bud_p  = (progress - 0.45) / 0.40
    rib_p  = (progress - 0.55) / 0.30
    text_p = (progress - 0.78) / 0.22

    # стебли
    stem_width = max(2, width // 180)
    for dx, dy in ((-56, -105), (58, -108), (-16, -140), (22, -135), (0, -160)):
        _draw_stem(surface, cx, int(height * 0.72), cx + dx, cy + dy, stem_width, stem_p)

    # листья
    for dx, dy, ang, size, curve in (
        (-88, -42, 2.7, 46, 0.6),
        (88, -34, 0.45, 46, -0.6),
        (-48, -112, 2.2, 40, 0.5),
        (56, -104, 0.95, 40, -0.5),
        (-12, 30, 2.9, 36, 0.4),
        (14, 34, 0.25, 36, -0.4),
    ):
        _draw_leaf(surface, cx + dx, cy + dy, size, ang, leaf_p, curve)

    # 4 розы + 3 бутона
    palettes = [
        ((186, 62, 52), (232, 104, 86), (255, 190, 150), (255, 226, 200)),   # персик
        ((190, 128, 106), (238, 186, 154), (255, 222, 186), (255, 244, 222)),# крем
        ((186, 68, 48), (234, 132, 96), (255, 196, 152), (255, 228, 190)),   # абрикос
        ((150, 54, 78), (214, 112, 132), (246, 172, 174), (255, 214, 210)),  # розовый
    ]
    roses = [
        (cx - 62, cy - 92, 68, palettes[0], 0.00),
        (cx + 64, cy - 108, 76, palettes[1], 0.06),
        (cx - 54, cy + 8, 64, palettes[2], 0.12),
        (cx + 72, cy + 16, 62, palettes[3], 0.04),
    ]
    for rx, ry, rad, pal, off in roses:
        _draw_rose(surface, rx, ry, rad, pal, rose_p + off, progress * 1.5)

    buds = [
        (cx - 104, cy - 148, 26, palettes[0]),
        (cx + 108, cy - 134, 26, palettes[3]),
        (cx, cy - 46, 22, palettes[2]),
    ]
    for bx, by, rad, pal in buds:
        _draw_rose(surface, bx, by, rad, pal, bud_p, progress * 2.0 + 1.0)

    # лента
    _draw_ribbon(surface, cx, int(height * 0.72), rib_p, progress * math.pi * 2)

    # Надписи
    tp = _ease(text_p)
    if tp > 0.01:
        f_cn = _load_font(max(18, width // 18), bold=True)
        f_ru = _load_font(max(13, width // 32))

        text_cn = f_cn.render(TEXT_CN, True, (255, 220, 172))
        rect_cn = text_cn.get_rect(center=(width // 2, int(height * 0.905)))
        shadow = f_cn.render(TEXT_CN, True, (0, 0, 0))
        shadow.set_alpha(int(255 * tp))
        text_cn.set_alpha(int(255 * tp))
        surface.blit(shadow, rect_cn.move(2, 2))
        surface.blit(text_cn, rect_cn)

        text_ru = f_ru.render(TEXT_RU, True, (198, 180, 172))
        text_ru.set_alpha(int(255 * tp))
        rect_ru = text_ru.get_rect(center=(width // 2, int(height * 0.952)))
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
        frames.append(_render_frame(width, height, p))
    return frames
