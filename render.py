import base64
import io
import math
import os
import random

import pygame

FONT_PATH = "/home/pyodide/NotoSansSC-Regular.otf"
TEXT_CN = "我的乖乖 Gui gui❤️"
TEXT_RU = "Моей родной Gui gui ❤️"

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
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def _ease_io(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _lerp(a, b, t):
    return a + (b - a) * t


def _blend(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _soft_glow(surface, color, center, radius, alpha=255):
    if radius <= 0.5:
        return
    r = int(radius)
    size = r * 2 + 2
    temp = pygame.Surface((size, size), pygame.SRCALPHA)
    layers = 8
    for i in range(layers, 0, -1):
        rr = max(1, int(r * i / layers))
        a = int(alpha * (0.07 if i > 3 else 0.16))
        pygame.draw.circle(temp, (*color[:3], min(255, a)), (r + 1, r + 1), rr)
    surface.blit(temp, (int(center[0] - r - 1), int(center[1] - r - 1)))


def _petal_polygon(cx, cy, length, width, angle, curl=0.0, steps=24):
    """Форма лепестка розы с закрученным кончиком."""
    pts = []
    ca, sa = math.cos(angle), math.sin(angle)
    for i in range(steps + 1):
        t = i / steps
        # ширина лепестка: узкое основание, широкий верх, лёгкая выемка
        w = math.sin(math.pi * t ** 0.75) ** 0.85
        w *= (1.0 - 0.12 * abs(t - 0.85))
        y = width * w
        x = length * t
        # закручивание кончика
        bend = curl * length * (t ** 2.4)
        rx = x * ca - y * sa + (-sa) * bend
        ry = x * sa + y * ca + (ca) * bend
        pts.append((cx + rx, cy + ry))
    # обратная сторона (симметрично)
    back = []
    for i in range(steps, -1, -1):
        t = i / steps
        w = math.sin(math.pi * t ** 0.75) ** 0.85
        w *= (1.0 - 0.12 * abs(t - 0.85))
        y = -width * w
        x = length * t
        bend = curl * length * (t ** 2.4)
        rx = x * ca - y * sa + (-sa) * bend
        ry = x * sa + y * ca + (ca) * bend
        back.append((cx + rx, cy + ry))
    return pts + back


def _shade_petal(surface, pts, base_color, light_dir, cx, cy, length):
    """Заливка лепестка с градиентом от основания к кончику и тенью."""
    if len(pts) < 3:
        return
    # база — темнее, кончик — светлее
    dark = _blend(base_color, (20, 8, 12), 0.45)
    light = _blend(base_color, (255, 235, 215), 0.35)

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    w = max(1, int(maxx - minx) + 2)
    h = max(1, int(maxy - miny) + 2)
    if w * h > 24000:
        # слишком большой — рисуем плоским
        pygame.draw.polygon(surface, base_color, pts)
        return

    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    shifted = [(x - minx, y - miny) for x, y in pts]
    pygame.draw.polygon(mask, (255, 255, 255, 255), shifted)

    grad = pygame.Surface((w, h), pygame.SRCALPHA)
    for yy in range(h):
        t = yy / max(1, h - 1)
        # свет падает сверху-слева
        col = _blend(light, dark, t)
        pygame.draw.line(grad, col, (0, yy), (w, yy))
    grad.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(grad, (int(minx), int(miny)))


def _draw_rose(surface, cx, cy, radius, palette, openness: float, phase: float):
    scale = _ease(openness)
    if scale <= 0.01:
        return

    c_deep, c_mid, c_light, c_core = palette
    # Общее свечение бутона
    _soft_glow(surface, c_mid, (cx, cy), radius * (1.25 + 0.35 * scale), int(75 * scale))

    # Задние лепестки (тёмные, раскрытые наружу)
    back_count = 7
    for k in range(back_count):
        ang = 2 * math.pi * k / back_count + phase * 0.4 + 0.3
        l = radius * (0.85 + 0.12 * math.sin(k * 1.7 + phase))
        p_open = _ease((openness - 0.05) / 0.55)
        pts = _petal_polygon(
            cx + math.cos(ang) * radius * 0.12,
            cy + math.sin(ang) * radius * 0.12,
            l * (0.55 + 0.45 * p_open),
            radius * 0.42 * (0.65 + 0.35 * p_open),
            ang,
            curl=0.28 * (1 - p_open * 0.4),
        )
        _shade_petal(surface, pts, c_deep, (0, -1), cx, cy, l)

    # Средние лепестки (слоями, закручены по спирали)
    mid_count = 5
    for k in range(mid_count):
        ang = 2 * math.pi * k / mid_count + phase * 0.7 + 1.2
        l = radius * (0.68 + 0.08 * math.sin(k * 2.3 + phase))
        p_open = _ease((openness - 0.20) / 0.55)
        pts = _petal_polygon(
            cx + math.cos(ang) * radius * 0.08,
            cy + math.sin(ang) * radius * 0.08,
            l * (0.5 + 0.5 * p_open),
            radius * 0.36 * (0.6 + 0.4 * p_open),
            ang + 0.35,
            curl=0.36,
        )
        _shade_petal(surface, pts, c_mid, (0, -1), cx, cy, l)

    # Внутренние лепестки (светлые, плотная спираль)
    front_count = 4
    for k in range(front_count):
        ang = 2 * math.pi * k / front_count + phase * 1.1 + 2.2
        l = radius * (0.46 + 0.06 * math.sin(k * 3.1 + phase))
        p_open = _ease((openness - 0.35) / 0.45)
        pts = _petal_polygon(
            cx + math.cos(ang) * radius * 0.04,
            cy + math.sin(ang) * radius * 0.04,
            l * (0.45 + 0.55 * p_open),
            radius * 0.28 * (0.55 + 0.45 * p_open),
            ang + 0.7,
            curl=0.5,
        )
        _shade_petal(surface, pts, c_light, (0, -1), cx, cy, l)

    # Центральная спираль (бутончик)
    if scale > 0.3:
        core_r = radius * 0.20 * scale
        _soft_glow(surface, c_core, (cx, cy), core_r * 1.8, 200)
        pygame.draw.circle(surface, c_deep, (int(cx), int(cy)), max(1, int(core_r)))
        pygame.draw.circle(surface, c_light, (int(cx - core_r * 0.2), int(cy - core_r * 0.2)), max(1, int(core_r * 0.55)))
        pygame.draw.circle(surface, (255, 245, 230), (int(cx - core_r * 0.3), int(cy - core_r * 0.3)), max(1, int(core_r * 0.22)))


def _draw_leaf(surface, cx, cy, size, angle, grow: float, curve: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    length = size * g
    ca, sa = math.cos(angle), math.sin(angle)
    nx, ny = -sa, ca
    tip_x = cx + ca * length + nx * curve * length * 0.35
    tip_y = cy + sa * length + ny * curve * length * 0.35
    mid_x = cx + ca * length * 0.5 + nx * curve * length * 0.15
    mid_y = cy + sa * length * 0.5 + ny * curve * length * 0.15
    pts = [
        (cx, cy),
        (mid_x + nx * length * 0.18, mid_y + ny * length * 0.18),
        (tip_x, tip_y),
        (mid_x - nx * length * 0.18, mid_y - ny * length * 0.18),
    ]
    pygame.draw.polygon(surface, (22, 64, 44), pts)
    pts_hi = [
        (cx + (pts[1][0] - cx) * 0.85, cy + (pts[1][1] - cy) * 0.85),
        (cx + (pts[2][0] - cx) * 0.92, cy + (pts[2][1] - cy) * 0.92),
        (cx + (pts[3][0] - cx) * 0.6, cy + (pts[3][1] - cy) * 0.6),
    ]
    pygame.draw.polygon(surface, (48, 118, 72), [(cx, cy)] + pts_hi)
    pygame.draw.line(surface, (96, 170, 112), (cx, cy), (tip_x, tip_y), max(1, int(size * 0.045 * g)))
    # боковые прожилки
    for f in (0.35, 0.6):
        bx = cx + ca * length * f
        by = cy + sa * length * f
        pygame.draw.line(surface, (76, 146, 92), (bx, by), (bx + nx * length * 0.12 * curve, by + ny * length * 0.12 * curve), 1)


def _draw_stem(surface, x0, y0, x1, y1, width, grow: float):
    g = _ease(grow)
    if g <= 0.01:
        return
    ex = _lerp(x0, x1, g)
    ey = _lerp(y0, y1, g)
    pygame.draw.line(surface, (16, 36, 22), (x0 + 2, y0 + 2), (ex + 2, ey + 2), width)
    pygame.draw.line(surface, (32, 84, 52), (x0, y0), (ex, ey), width)
    pygame.draw.line(surface, (86, 146, 86), (x0 - 1, y0), (ex - 1, ey), max(1, width // 3))


def _draw_ribbon(surface, cx, cy, grow: float, sway: float):
    g = _ease(grow)
    if g <= 0.01:
        return

    def bezier(p0, p1, p2, steps=22):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((x, y))
        return pts

    sway_x = math.sin(sway * 2.4) * 4 * g
    for sign in (-1, 1):
        wing = bezier(
            (cx, cy),
            (cx + sign * 58 * g, cy - 34 * g + sway_x),
            (cx + sign * 118 * g, cy + 12 * g),
        )
        pygame.draw.lines(surface, (150, 96, 66), False, wing, max(3, int(13 * g)))
        pygame.draw.lines(surface, (232, 172, 122), False, wing, max(2, int(8 * g)))
        pygame.draw.lines(surface, (255, 224, 182), False, wing, max(1, int(3 * g)))
        # складка внутри
        inner = bezier(
            (cx + sign * 8 * g, cy + 4 * g),
            (cx + sign * 48 * g, cy - 14 * g + sway_x),
            (cx + sign * 96 * g, cy + 14 * g),
        )
        pygame.draw.lines(surface, (168, 108, 76), False, inner, max(1, int(4 * g)))
        # хвосты
        tail = bezier(
            (cx + sign * 6 * g, cy + 6 * g),
            (cx + sign * 34 * g, cy + 48 * g),
            (cx + sign * 78 * g, cy + 108 * g),
        )
        pygame.draw.lines(surface, (140, 88, 60), False, tail, max(3, int(11 * g)))
        pygame.draw.lines(surface, (220, 160, 112), False, tail, max(2, int(7 * g)))
        pygame.draw.lines(surface, (255, 222, 180), False, tail, max(1, int(2 * g)))

    _soft_glow(surface, (255, 224, 174), (cx, cy), 24 * g, 190)
    pygame.draw.circle(surface, (160, 104, 70), (int(cx), int(cy)), max(2, int(16 * g)))
    pygame.draw.circle(surface, (238, 178, 126), (int(cx), int(cy)), max(2, int(12 * g)))
    pygame.draw.circle(surface, (255, 230, 190), (int(cx - 2), int(cy - 2)), max(1, int(6 * g)))


def _draw_star(surface, x, y, size, bright, twinkle: float):
    a = int(max(0, min(255, bright * twinkle)))
    if a <= 4:
        return
    s = size * 3.0
    pygame.draw.line(surface, (255, 242, 224, a), (x - s, y), (x + s, y), 1)
    pygame.draw.line(surface, (255, 242, 224, a), (x, y - s), (x, y + s), 1)
    _soft_glow(surface, (255, 244, 226), (x, y), size * 2.6, int(a * 0.85))
    pygame.draw.circle(surface, (255, 252, 244), (int(x), int(y)), max(1, int(size * 0.55)))


def _render_frame(width: int, height: int, progress: float) -> str:
    rng = random.Random(47)
    surface = pygame.Surface((width, height), pygame.SRCALPHA)

    # Тёмный фон с виньеткой
    for y in range(height):
        t = y / height
        col = (int(_lerp(9, 20, t)), int(_lerp(7, 12, t)), int(_lerp(16, 28, t)))
        pygame.draw.line(surface, col, (0, y), (width, y))

    # Тёплый ореол от букета
    _soft_glow(surface, (255, 150, 110), (width // 2, int(height * 0.66)), width * 0.62, int(70 * _ease(progress)))
    _soft_glow(surface, (255, 196, 140), (width // 2, int(height * 0.60)), width * 0.34, int(50 * _ease(progress)))

    # Звёзды
    tw = 0.55 + 0.45 * math.sin(progress * math.pi * 2)
    for i in range(80):
        sx = rng.randint(0, width)
        sy = rng.randint(0, int(height * 0.72))
        base = 110 + rng.randint(0, 140)
        _draw_star(surface, sx, sy, rng.choice((0.6, 0.9, 1.1, 1.5)), base, tw * (0.45 + 0.55 * rng.random()))
    for _ in range(12):
        sx = rng.randint(20, width - 20)
        sy = rng.randint(20, int(height * 0.62))
        _draw_star(surface, sx, sy, 2.1, 235, tw)

    cx, cy = width // 2, int(height * 0.55)

    stem_p = (progress - 0.00) / 0.28
    leaf_p = (progress - 0.10) / 0.32
    rose_p = (progress - 0.24) / 0.58
    bud_p = (progress - 0.42) / 0.42
    rib_p = (progress - 0.54) / 0.30
    text_p = (progress - 0.76) / 0.24

    # Стебли
    stem_width = max(2, width // 170)
    for dx, dy in ((-56, -104), (58, -108), (-16, -142), (22, -136), (0, -162)):
        _draw_stem(surface, cx, int(height * 0.72), cx + dx, cy + dy, stem_width, stem_p)

    # Листья
    for dx, dy, ang, size, curve in (
        (-92, -44, 2.72, 48, 0.6),
        (92, -36, 0.42, 48, -0.6),
        (-50, -116, 2.18, 42, 0.5),
        (58, -108, 0.98, 42, -0.5),
        (-16, 28, 2.95, 38, 0.4),
        (18, 32, 0.22, 38, -0.4),
    ):
        _draw_leaf(surface, cx + dx, cy + dy, size, ang, leaf_p, curve)

    # Палитры роз: (глубокий, средний, светлый, сердцевина)
    palettes = [
        ((108, 34, 42), (194, 72, 68), (246, 148, 122), (255, 222, 196)),   # персиковая роза
        ((122, 76, 66), (206, 148, 120), (248, 206, 174), (255, 242, 220)), # кремовая
        ((118, 38, 38), (204, 88, 66), (250, 162, 126), (255, 228, 194)),   # абрикосовая
        ((98, 34, 58), (188, 84, 108), (242, 156, 164), (255, 218, 214)),   # розово-пудровая
    ]
    roses = [
        (cx - 62, cy - 94, 72, palettes[0], 0.00),
        (cx + 64, cy - 110, 80, palettes[1], 0.06),
        (cx - 54, cy + 8, 68, palettes[2], 0.12),
        (cx + 72, cy + 16, 66, palettes[3], 0.04),
    ]
    for rx, ry, rad, pal, off in roses:
        _draw_rose(surface, rx, ry, rad, pal, rose_p + off, progress * 1.5)

    buds = [
        (cx - 108, cy - 150, 28, palettes[0]),
        (cx + 112, cy - 136, 28, palettes[3]),
        (cx, cy - 48, 24, palettes[2]),
    ]
    for bx, by, rad, pal in buds:
        _draw_rose(surface, bx, by, rad, pal, bud_p, progress * 2.0 + 1.0)

    # Лента
    _draw_ribbon(surface, cx, int(height * 0.72), rib_p, progress * math.pi * 2)

    # Надписи
    tp = _ease(text_p)
    if tp > 0.01:
        f_cn = _load_font(max(18, width // 18), bold=True)
        f_ru = _load_font(max(13, width // 32))

        text_cn = f_cn.render(TEXT_CN, True, (255, 222, 176))
        rect_cn = text_cn.get_rect(center=(width // 2, int(height * 0.905)))
        shadow = f_cn.render(TEXT_CN, True, (0, 0, 0))
        shadow.set_alpha(int(255 * tp))
        text_cn.set_alpha(int(255 * tp))
        surface.blit(shadow, rect_cn.move(2, 2))
        surface.blit(text_cn, rect_cn)

        text_ru = f_ru.render(TEXT_RU, True, (202, 184, 176))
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
