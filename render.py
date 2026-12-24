import base64
import io
import os

import pygame
import starlit_roses as sr

FONT_PATH = "/home/pyodide/NotoSansSC-Regular.otf"
TEXT_CN = "我的乖乖 Gui gui❤️"


def _init_display() -> None:
    """Инициализация pygame под Pyodide (без dummy-драйвера)."""
    pygame.init()
    try:
        pygame.display.set_mode((1, 1))
    except Exception:
        # В Pyodide/emscripten дисплей может быть недоступен — это нормально,
        # Surface всё равно создаётся через pygame.Surface.
        pass


def _load_font(size: int) -> pygame.font.Font:
    if os.path.isfile(FONT_PATH):
        try:
            return pygame.font.Font(FONT_PATH, size)
        except Exception:
            pass
    for name in ("notosanssc", "notosanscjk", "microsoftyahei", "simhei", "pingfangsc", "sans"):
        try:
            matched = pygame.font.match_font(name)
            if matched:
                return pygame.font.Font(matched, size)
        except Exception:
            continue
    return pygame.font.Font(None, size)


def _draw_dedication(surface: pygame.Surface) -> None:
    w, h = surface.get_size()
    size = max(14, w // 22)
    font = _load_font(size)
    text = font.render(TEXT_CN, True, (255, 214, 165))
    rect = text.get_rect(center=(w // 2, int(h * 0.94)))
    shadow = font.render(TEXT_CN, True, (0, 0, 0))
    surface.blit(shadow, rect.move(2, 2))
    surface.blit(text, rect)


def render_png(width: int = 540, height: int = 960) -> str:
    sr.WIDTH = width
    sr.HEIGHT = height
    sr.SUPERSAMPLE = 1
    sr.SPRITE_DETAIL = 0.75
    sr.CELL_SAMPLES = (2, 3)
    sr.SKY_DOTS = 70
    sr.SPARKLES = 12
    sr.MAX_SAMPLE_PIXELS = 900_000

    _init_display()

    painter = sr.Painter(width, height)
    surface = painter.draw()

    _draw_dedication(surface)

    buf = io.BytesIO()
    pygame.image.save(surface, buf, "result.png")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("ascii")
