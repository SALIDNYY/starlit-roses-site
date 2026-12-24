from __future__ import annotations

import hashlib
import math
import os
import platform
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pygame


# ---------- мобильный авто-тюнинг ----------
def _is_mobile() -> bool:
    return platform.system() == "Android" or "arm" in platform.machine().lower()


_MOBILE = _is_mobile()

WIDTH, HEIGHT = (720, 1280) if _MOBILE else (1080, 1920)
BACKGROUND = (0, 0, 0)
SEED = 47
VIEW_WIDTH = 1.0

FRAME_WIDTH = 752.0
CAMERA_CENTER = (376.0, 700.0)
BOUQUET_TILT = -0.0242
BOUQUET_SHIFT = (0.0, 6.28)
SPRITE_DETAIL = 0.85 if _MOBILE else 1.25
SUPERSAMPLE = 1 if _MOBILE else 2

CHAR_SIZE = 6.75
LINE_HEIGHT = 0.90
BOLD = True
CELL_SAMPLES = (2, 3) if _MOBILE else (3, 5)
CELL_FILL = 0.66
BRIGHTNESS = 1.24
SHARPNESS = 0.75
GLOW_INTENSITY = 0.921
GLOW_TINT = 0.24
EDGE_CONTRAST, EDGE_SHARE = 0.09, 0.30
EDGE_FILL = 0.35
EDGE_LIGHT = 1.10
DARKEST_LETTER = 0.035
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"
HUD_SIZE, HUD_MARGIN = 26, 56
USERNAME = "diamondart.dev"
HUD_COLOR = (225, 225, 230)
HUD_DIM = (134, 118, 104)

KNOT = (370.0, 862.0)
LIGHT = (-0.50, -0.70, 0.52)
PEACH, CREAM, APRICOT, MAUVE, SALMON = range(5)

ROSES = (
    (246.42, 409.60, 118.0, -0.16, -1.00, 0.4, 0.88, PEACH, -0.0327),
    (458.30, 369.30, 140.0, 0.30, -2.70, 2.2, 0.50, CREAM, 0.0221),
    (253.39, 603.56, 120.0, -0.18, -0.34, 1.2, 1.00, APRICOT, 0.0184),
    (486.80, 568.98, 117.0, 0.34, -0.36, 4.1, 0.97, MAUVE, -0.0340),
)
BUDS = (
    (184, 272, 70.0, -0.55, -2.6, 0.6, 0.50, SALMON, -0.0385),
    (590, 346, 70.0, 0.95, -2.5, 2.0, 0.50, SALMON, 0.0402),
    (372, 480, 54.0, -0.05, -2.4, 3.2, 0.50, SALMON, -0.0020),
)
PETAL_LAYERS = ((0.00, 2), (0.15, 3), (0.32, 3), (0.52, 4), (0.76, 4), (1.00, 5))
PETAL_STRAY, LEAN_STRAY = 0.24, 0.13
BUD_LAYERS = ((0.00, 2), (0.16, 3), (0.34, 3), (0.52, 4))
PETAL_RUFFLE = 0.030
PETAL_POINT, PETAL_ROLL = 0.11, 0.15
FOLD_SHADOW = 0.66
SEPALS = 5

PAPER_BACK = (
    (((455, 640), (470, 520), (560, 500), (676, 437), (656, 560), (560, 730)), (150, 104, 106), (255, 222, 198), 0.92, 0.60),
    (((150, 740), (98, 628), (116, 550), (170, 578), (262, 540), (330, 640)), (150, 110, 118), (255, 226, 204), 0.92, 0.62),
    (((170, 705), (240, 610), (372, 560), (500, 610), (578, 690)), (70, 42, 52), (158, 104, 100), 0.92, 0.30),
)
PAPER_FRONT = (
    (((236, 828), (148, 742), (61, 645), (102, 616), (196, 716), (344, 800)), (138, 112, 134), (246, 222, 222), 0.96, 0.55),
    (((402, 800), (545, 708), (628, 618), (734, 615), (628, 742), (520, 836), (420, 838)), (134, 108, 132), (248, 222, 216), 0.96, 0.54),
)
PAPER_SKIRT = (((322, 872), (291, 972), (303, 1001), (342, 984), (404, 1020), (426, 984), (398, 876)),
               (130, 104, 130), (240, 218, 224), 0.96, 0.52)
PAPER_TILTS = (-0.0059, -0.0024, 0.0047, 0.0049, -0.0020)
PAPER_CREASES = 6

STEMS = (
    ((364, 850), (330, 680), (250, 440), 5.4),
    ((372, 850), (402, 640), (456, 400), 5.4),
    ((362, 850), (320, 760), (262, 640), 5.4),
    ((376, 850), (420, 740), (486, 610), 5.4),
    ((360, 850), (330, 560), (192, 284), 4.6),
    ((378, 850), (440, 640), (584, 362), 4.6),
    ((369, 850), (376, 680), (372, 494), 4.2),
    ((366, 850), (350, 740), (330, 640), 4.0),
    ((374, 850), (392, 740), (410, 640), 4.0),
)
LOWER_STEMS = (
    ((358, 880), (330, 1010), (290, 1084), 5.2),
    ((362, 880), (342, 1030), (305, 1130), 5.6),
    ((372, 880), (362, 1040), (350, 1150), 5.0),
    ((368, 880), (350, 1040), (336, 1186), 6.4),
    ((376, 880), (384, 1010), (386, 1116), 4.6),
    ((378, 880), (396, 1010), (406, 1096), 4.4),
    ((382, 880), (412, 1030), (438, 1136), 5.6),
    ((384, 880), (420, 1000), (446, 1076), 4.8),
)
LEAVES = (
    ((224, 338), (246, 290), (308, 264), 15.0, 0.95),
    ((204, 392), (182, 352), (138, 334), 17.0, 1.00),
    ((540, 440), (584, 412), (648, 430), 14.0, 0.85),
    ((212, 530), (178, 506), (138, 514), 15.0, 0.95),
    ((520, 500), (560, 478), (604, 500), 14.0, 0.75),
    ((330, 560), (352, 520), (386, 506), 22.0, 0.35),
    ((350, 720), (300, 676), (196, 742), 21.0, 0.80),
    ((352, 706), (352, 660), (408, 640), 21.0, 0.40),
    ((388, 742), (430, 690), (488, 748), 21.0, 0.38),
    ((330, 760), (300, 716), (262, 738), 17.0, 0.35),
    ((398, 700), (424, 660), (440, 628), 15.0, 0.40),
)
LEAF_TILTS = (-0.0518, -0.0007, 0.0520, -0.0127, -0.0487, 0.0253, 0.0422, -0.0361, -0.0329, 0.0446, 0.0214)
BOW_RINGS = (
    (((0, 0), (-42, -14), (-96, -10), (-136, 4), (-122, 60), (-70, 44), (-28, 18), (0, 6)), 21.0, (0.30, 0.95), 0.4),
    (((0, 0), (36, -14), (86, -14), (134, 16), (112, 74), (66, 48), (28, 18), (0, 6)), 21.0, (-0.26, 0.96), 1.4),
)
LEFT_TAIL = (((-4, 6), (-34, 52), (-96, 92), (-178, 122), (-232, 186), (-240, 246), (-212, 306)), 25.0, 0.5,
             (5.0696, 3.3560, 4.5696, 3.9272))
RIGHT_TAIL = (((6, 6), (34, 66), (92, 116), (176, 114), (262, 96), (312, 134), (298, 214), (214, 282), (100, 330)), 27.0, 2.4,
              (0.6864, 5.2560, 4.5696, 5.8272))
BOW_TILT = -0.0224
RIBBON_TWIST = 0.95
RIBBON_BEND, RIBBON_WAVES = 13.0, 5.5
RIBBON_FORK = 0.030

SHEEN, SHEEN_DEPTH = 1.7136, 0.16
DAPPLE_WIDTH, DAPPLE_DEPTH = 120.0, 1.0
DAPPLE_SHIFT = (1.7136, 4.5696)
DAPPLE_SHADE, DAPPLE_SUN = (0.72, 0.64, 0.74), (1.06, 1.00, 0.94)

BACK_PETALS = (
    ((251.0, 324.7), 48.86, (-0.732, -0.296, 2.598), 0.921, 1.0, PEACH),
    ((226.2, 233.2), 29.96, (0.274, 0.410, 1.131), 0.866, 1.0, PEACH),
    ((349.6, 192.3), 30.17, (-0.245, 0.567, 5.408), 0.952, 1.0, PEACH),
    ((316.2, 216.7), 32.72, (0.672, 0.597, 3.703), 0.777, 1.0, PEACH),
    ((276.5, 189.3), 50.43, (-0.672, 0.978, 3.084), 0.808, 1.0, PEACH),
    ((231.2, 220.9), 41.89, (-0.331, 1.037, 1.564), 0.851, 1.0, PEACH),
    ((279.7, 252.2), 47.54, (0.750, -0.114, 0.414), 0.987, 1.0, PEACH),
    ((364.0, 296.4), 28.72, (0.454, -0.187, 2.804), 0.874, 1.0, PEACH),
    ((72.4, -65.8), 6.53, (-0.222, 1.195, 2.530), 0.958, 0.529, PEACH),
    ((261.3, 296.6), 6.63, (0.099, 0.665, 4.635), 0.790, 0.435, PEACH),
)
FRONT_PETALS = (
    ((536.0, 272.4), 38.46, (0.243, 0.434, 4.792), 0.755, 1.0, CREAM),
    ((524.8, 78.7), 29.33, (-0.705, -0.188, 2.785), 0.881, 1.0, MAUVE),
    ((515.9, 382.7), 35.54, (0.680, -0.143, 2.467), 0.873, 1.0, CREAM),
    ((397.8, 114.9), 53.78, (0.314, 0.661, 3.672), 0.811, 1.0, APRICOT),
    ((303.0, 616.3), 36.07, (-0.684, 1.020, 1.190), 0.991, 0.998, APRICOT),
    ((368.1, 298.6), 26.00, (0.535, 1.168, 1.084), 0.846, 1.0, MAUVE),
    ((500.2, 87.1), 50.36, (0.535, 0.306, 4.589), 0.923, 1.0, CREAM),
    ((240.4, 510.2), 27.02, (-0.218, 1.053, 5.076), 0.905, 1.0, APRICOT),
    ((373.4, 326.5), 33.72, (-0.510, 0.411, 1.140), 0.846, 1.0, MAUVE),
    ((604.0, 249.1), 52.20, (0.346, 0.558, 4.395), 0.965, 1.0, CREAM),
    ((47.9, 308.5), 27.55, (0.608, 0.015, 6.259), 0.791, 1.0, APRICOT),
    ((522.5, 383.6), 32.77, (0.684, 0.211, 1.060), 0.760, 1.0, MAUVE),
    ((473.8, -26.9), 26.47, (0.102, 0.257, 4.132), 0.844, 1.0, CREAM),
    ((242.0, 342.4), 37.95, (-0.125, 1.188, 3.906), 0.870, 1.0, APRICOT),
    ((437.9, 310.0), 42.79, (0.402, 0.697, 4.916), 0.796, 1.0, MAUVE),
    ((373.1, 220.9), 30.95, (-0.169, 1.056, 3.478), 0.769, 1.0, CREAM),
    ((224.0, 379.3), 28.35, (0.454, 0.510, 2.647), 0.965, 1.0, APRICOT),
    ((471.0, 445.1), 26.65, (0.544, 1.108, 5.389), 0.853, 1.0, MAUVE),
    ((417.1, 256.0), 51.21, (-0.206, 0.234, 0.669), 0.940, 1.0, CREAM),
    ((182.0, 353.4), 47.07, (0.750, 1.187, 1.986), 0.762, 1.0, APRICOT),
    ((321.2, 361.2), 52.87, (0.213, 1.112, 3.178), 0.971, 1.0, MAUVE),
    ((351.5, 537.0), 10.08, (0.584, 1.166, 1.923), 0.780, 1.0, APRICOT),
    ((481.2, -25.0), 8.50, (-0.750, 0.620, 3.875), 0.975, 1.0, CREAM),
    ((399.6, 439.1), 8.62, (-0.245, -0.243, 4.339), 0.871, 1.0, MAUVE),
    ((154.7, 289.8), 14.75, (0.182, 0.681, 0.979), 0.974, 1.0, APRICOT),
    ((438.2, 12.7), 11.12, (0.720, 1.129, 5.908), 0.816, 1.0, CREAM),
    ((492.9, 522.4), 9.14, (-0.014, -0.299, 3.443), 0.872, 1.0, MAUVE),
)
PETAL_SLIM = 0.80
SKY_STARS = (
    (65, 805, 44, 0.42), (616, 850, 48, 0.43), (213, 150, 34, 0.43), (398, 252, 26, 0.96), (532, 1150, 25, 0.42),
    (652, 1268, 24, 0.72), (716, 938, 28, 0.77), (78, 522, 20, 0.43), (371, 153, 18, 0.62), (234, 1128, 17, 0.42),
    (130, 395, 16, 0.42), (176, 90, 16, 0.69), (302, 60, 17, 0.70), (640, 196, 22, 0.79), (520, 92, 15, 0.46),
    (700, 400, 16, 0.42), (40, 200, 18, 0.42), (78, 1010, 18, 0.67), (590, 1060, 14, 0.42), (30, 660, 14, 0.94),
    (560, 268, 13, 0.80), (470, 182, 12, 0.98), (700, 730, 13, 0.43), (110, 112, 12, 0.66),
)
STAR_LIGHT, STAR_THIN = 1.25, 1.0
SKY_DOTS = 90 if _MOBILE else 170
DOT_SIZE = (0.8, 2.6)
SPARKLES = 16 if _MOBILE else 34
SPARKLE_REACH = (10.0, 24.0)
SPARKLE_LIGHT, SPARKLE_SHARPNESS = 1.25, 8.0

ROSE_COLORS = (
    ((92, 38, 62), (226, 122, 92), (255, 206, 172), (214, 92, 56)),
    ((132, 78, 80), (238, 188, 160), (255, 238, 214), (222, 130, 88)),
    ((120, 50, 54), (234, 146, 114), (255, 218, 186), (222, 94, 54)),
    ((98, 42, 70), (220, 136, 146), (255, 208, 200), (190, 72, 92)),
    ((112, 36, 48), (232, 110, 96), (255, 190, 168), (210, 78, 70)),
)
RIM_PALE = (255, 232, 206)
RIM_WARM = (255, 178, 126)
PAPER_LINE = (126, 74, 92)
PAPER_WARM = (206, 132, 112)
STEM_DARK, STEM_LIGHT = (20, 34, 26), (116, 132, 78)
LEAF_DARK, LEAF_LIGHT = (12, 32, 30), (136, 152, 86)
RIBBON_DARK = (112, 62, 58)
RIBBON_BODY = (228, 166, 122)
RIBBON_LIGHT = (255, 224, 186)
RIBBON_SHINE = (255, 240, 218)
STAR_COLOR, STAR_WARM = (255, 238, 214), (255, 186, 112)
DOT_COLORS = ((255, 214, 160), (255, 246, 232), (214, 222, 255))

BLOOM_SCALE = 4
BLOOM_RADII = (2, 6, 18)
BLOOM_GAINS = (0.22, 0.17, 0.13)
BLOOM_THRESHOLD = 0.46
BLOOM_CEILING = 1.0
BLOOM_TINT = (1.0, 0.72, 0.48)

NONE_M, PETAL_M, STEM_M, LEAF_M, PAPER_M, RIBBON_M, SPARK_M = range(7)
WORDS = {
    PETAL_M: "rosepetalbloomstarlight",
    STEM_M: "stem",
    LEAF_M: "leaf",
    RIBBON_M: "ribbonsatin",
    SPARK_M: "*+\u00b7",
}
PAPER_STROKES = "\\|/"
EDGE_CHARS = "/\\|_-=()[]<>^v~'`\",.:;+*LJTYV7rjilcoxzbdpq"
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
TAU = 2 * math.pi

MAX_SAMPLE_PIXELS = 1_800_000 if _MOBILE else 7_000_000


# ---------- утилиты ----------
def tone(color) -> np.ndarray:
    return np.array(color, np.float32) / 255.0


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(first, second, amount) -> np.ndarray:
    amount = np.asarray(amount, np.float32)
    return first + (second - first) * amount[..., None]


def unit(vector) -> np.ndarray:
    vector = np.asarray(vector, np.float32)
    return vector / np.linalg.norm(vector)


def curve(points, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float32)
    padded = np.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    place = np.clip(t, 0.0, 1.0) * (len(points) - 1)
    index = np.minimum(place.astype(np.int64), len(points) - 2)
    f = (place - index)[..., None]
    a, b, c, d = (padded[index + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def bezier(start, control, end, t: np.ndarray) -> np.ndarray:
    start, control, end = (np.asarray(p, np.float32) for p in (start, control, end))
    t = t[..., None]
    return (1 - t) ** 2 * start + 2 * t * (1 - t) * control + t ** 2 * end


def sideways(line: np.ndarray) -> np.ndarray:
    along = np.gradient(line, axis=0)
    side = np.stack([-along[:, 1], along[:, 0]], -1)
    return side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)


def surface_normals(position: np.ndarray) -> np.ndarray:
    normal = np.cross(np.gradient(position, axis=0), np.gradient(position, axis=1))
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    return normal * np.where(normal[..., 2:] < 0, -1.0, 1.0)


def box_blur(image: np.ndarray, radius: int, axis: int) -> np.ndarray:
    pad = [(0, 0)] * image.ndim
    pad[axis] = (radius + 1, radius)
    total = np.cumsum(np.pad(image, pad), axis=axis, dtype=np.float32)
    size, width = image.shape[axis], 2 * radius + 1
    high = np.take(total, np.arange(width, width + size), axis=axis)
    return ((high - np.take(total, np.arange(size), axis=axis)) / width).astype(np.float32)


def soft_blur(image: np.ndarray, radius: int) -> np.ndarray:
    for _ in range(3):
        image = box_blur(box_blur(image, radius, 0), radius, 1)
    return image


class Sprite:
    def __init__(self, image: np.ndarray, kind: np.ndarray, low, detail: float):
        self.height, self.width = kind.shape
        self.image = image.reshape(-1, 7)
        self.kind = kind.reshape(-1)
        solid = self.image[:, 6] > 0
        self.seen = solid.copy()
        self.seen[:-self.width - 1] |= solid[self.width + 1:]
        self.low = np.asarray(low, np.float32)
        self.high = self.low + np.array([self.width, self.height]) / detail
        self.detail = detail


def wide_blur(image: np.ndarray, radius: float) -> np.ndarray:
    return soft_blur(image, max(1, round(radius)))


class Parts:
    def __init__(self):
        self.items = []

    def add(self, position, color, shine, kind: int, alpha=1.0) -> None:
        position = np.asarray(position, np.float32)
        shape = position.shape[:-1]
        layer = np.empty((*shape, 7), np.float32)
        opacity = np.broadcast_to(np.asarray(alpha, np.float32), shape)
        layer[..., :3] = np.broadcast_to(color, (*shape, 3)) * opacity[..., None]
        layer[..., 3:6] = np.broadcast_to(shine, (*shape, 3))
        layer[..., 6] = opacity
        self.items.append((position.reshape(-1, 3), layer.reshape(-1, 7), np.full(position.size // 3, kind, np.uint8)))

    def sprite(self, detail: float, shadow: float = 0.0, fold: float = 0.0) -> Sprite:
        bounds = np.stack([edge for position, _, _ in self.items for edge in (position[:, :2].min(axis=0), position[:, :2].max(axis=0))])
        pad = 4.0 + 12.0 * (shadow > 0)
        low = np.floor(bounds.min(axis=0) - pad)
        size = np.ceil((bounds.max(axis=0) + pad - low) * detail).astype(np.int64)
        fine = size * SUPERSAMPLE
        image = np.zeros((fine[0] * fine[1], 7), np.float32)
        kinds = np.zeros(fine[0] * fine[1], np.uint8)
        height = np.full(fine[0] * fine[1], -np.inf, np.float32)
        top = np.empty(fine[0] * fine[1], np.int64)
        for position, layer, kind in self.items:
            cell = ((position[:, :2] - low) * detail * SUPERSAMPLE).astype(np.int64)
            flat = cell[:, 1] * fine[0] + cell[:, 0]
            order = np.argsort(position[:, 2], kind="stable")
            top[flat[order]] = order
            chosen = order[(top[flat[order]] == order) & (position[order, 2] >= height[flat[order]])]
            target = flat[chosen]
            image[target], kinds[target], height[target] = layer[chosen], kind[chosen], position[chosen, 2]
        if fold:
            filled = np.flatnonzero(np.isfinite(height))
            self._shade_folds(image, filled, height[filled], fine, detail * SUPERSAMPLE, fold)
        if SUPERSAMPLE > 1:
            image = image.reshape(size[1], SUPERSAMPLE, size[0], SUPERSAMPLE, 7).mean(axis=(1, 3))
            kinds = kinds.reshape(size[1], SUPERSAMPLE, size[0], SUPERSAMPLE).max(axis=(1, 3))
        else:
            image = image.reshape(size[1], size[0], 7)
            kinds = kinds.reshape(size[1], size[0])
        if shadow:
            dark = wide_blur(image[..., 6], 3.6 * detail) * shadow
            image[..., 6] += (1 - image[..., 6]) * dark
        return Sprite(image, kinds, low, detail)

    @staticmethod
    def _shade_folds(image, filled, height, fine, scale: float, strength: float) -> None:
        depth = np.zeros((fine[1], fine[0], 2), np.float32)
        base = height.min()
        depth.reshape(-1, 2)[filled] = np.stack([height - base, np.ones_like(height)], -1)
        dark = np.zeros(len(filled), np.float32)
        for radius, reach, weight in ((0.9, 5.0, 0.60), (3.2, 12.0, 0.65)):
            soft = wide_blur(depth, radius * scale).reshape(-1, 2)[filled]
            above = soft[:, 0] / np.maximum(soft[:, 1], 1e-3) - (height - base)
            dark += weight * np.clip(above / reach, 0, 1)
        dark = np.clip(dark, 0, 1)[:, None] * strength
        image[filled, :3] *= 1 - dark * np.array([0.72, 1.0, 0.94], np.float32)
        image[filled, 3:6] *= 1 - 0.8 * dark


def facing(x: float, y: float, spin: float) -> np.ndarray:
    normal = unit((x, y, 1.0))
    side = unit(np.cross((0.0, 1.0, 0.0), normal))
    up = np.cross(normal, side)
    c, s = math.cos(spin), math.sin(spin)
    turn = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], np.float32)
    return turn @ np.stack([side, up, normal]).astype(np.float32)


def rose_profile(layer: float, opened: float):
    u = np.linspace(0, 1, 96)
    lean = math.radians(-9 * (1 - layer) + opened * (5 + 64 * layer ** 1.25))
    curl = math.radians(opened * (20 + 72 * layer ** 1.3))
    angle = math.radians(80) * (1 - smoothstep(0, 0.40, u)) + lean * smoothstep(0.08, 0.55, u) + curl * smoothstep(0.66, 1.0, u)
    length = (0.60 + 0.42 * layer) / len(u)
    radius = 0.14 * layer * (0.5 + 0.5 * opened) + length * np.cumsum(np.sin(angle))
    radius *= 0.42 + 0.58 * smoothstep(0.0, 0.24, layer)
    return u, radius, 0.05 * (1 - layer) + length * np.cumsum(np.cos(angle))


def rose_petal(u, v, layer: float, around: float, opened: float, wave, size: float) -> np.ndarray:
    spots, radii, heights = rose_profile(layer, opened)
    ripple = np.sin(4.4 * v + wave[0]) + 0.6 * np.sin(9.5 * v + wave[1])
    tip = 1 - (0.10 + 0.20 * layer) * np.abs(v) ** 3 - PETAL_POINT * layer * (1 - np.exp(-(v / 0.30) ** 2))
    along = u * tip
    half = math.radians(118 - 66 * layer ** 0.8) * (0.52 + 0.48 * smoothstep(0.0, 0.6, u))
    angle = around + half * v
    ruffle = PETAL_RUFFLE * (0.4 + layer) * ripple * u ** 4
    spiral = 1 + 0.17 * v * (1 - 0.45 * layer) + 0.10 * layer * v ** 4 * u ** 2
    radius = size * (np.interp(along, spots, radii) * spiral + ruffle)
    height = size * (np.interp(along, spots, heights) + 0.8 * ruffle - PETAL_ROLL * opened * layer * np.abs(v) ** 3 * u ** 3)
    return np.stack([radius * np.cos(angle), radius * np.sin(angle), height], -1).astype(np.float32)


def rose_color(u, v, light, heart, palette: int) -> np.ndarray:
    shadow, body, pale, warm = (tone(color) for color in ROSE_COLORS[palette])
    color = mix(shadow, body, smoothstep(0.06, 0.46, light))
    color = mix(color, pale, smoothstep(0.52, 0.94, light + 0.10 * (u - 0.6)))
    vein = np.exp(-(np.sin(math.pi * (3.5 * v + 0.4 * np.sin(3 * u) * v)) / 0.16) ** 2)
    color = color * (1 - 0.07 * vein * smoothstep(0.25, 0.6, u) * smoothstep(1.0, 0.8, u))[..., None]
    return mix(color, warm * (0.45 + 0.75 * light)[..., None], heart)


def build_rose(spec, number: int, detail: float, bud: bool = False) -> Sprite:
    _, _, size, tilt_x, tilt_y, spin, opened, palette, _ = spec
    rng = np.random.default_rng((SEED, 10 + bud, number))
    matrix = facing(tilt_x, tilt_y, spin)
    toward, sun = unit(LIGHT[:2]), unit(LIGHT)
    parts = Parts()
    for level, (layer, count) in enumerate(BUD_LAYERS if bud else PETAL_LAYERS):
        rows, columns = (max(14, round(side * size * detail * SUPERSAMPLE)) for side in (1.05 + 0.15 * layer, 0.95 + 1.45 * layer))
        u, v = np.meshgrid(np.linspace(0.12 * (1 - layer), 1, rows, dtype=np.float32), np.linspace(-1, 1, columns, dtype=np.float32), indexing="ij")
        for petal in range(count):
            wave = rng.uniform(0, TAU, 2)
            around = TAU * (petal + 0.5 * (level % 2)) / count + rng.normal(0, PETAL_STRAY * (0.4 + 0.6 * layer)) + 0.8 * level - 1.5 * (1 - opened)
            own = size * rng.uniform(0.94, 1.06)
            leaning = opened * (1 + rng.uniform(-LEAN_STRAY, LEAN_STRAY) * (0.3 + layer))
            place = rose_petal(u, v, layer, around, leaning, wave, own) @ matrix
            normal = surface_normals(place)
            lean = (place[..., 0] * toward[0] + place[..., 1] * toward[1]) / size
            light = 0.06 + 0.62 * np.clip(normal @ sun, 0, 1) + 0.22 * lean + 0.12 * u + rng.uniform(-0.06, 0.06)
            heart = (0.62 * (1 - layer) ** 1.7 + 0.16) * smoothstep(1.0, 0.35, u)
            edge = np.maximum(smoothstep(0.955, 0.985, u), smoothstep(0.945, 0.985, np.abs(v)) * smoothstep(0.5, 0.8, u))
            color = rose_color(u, v, light, heart, palette)
            color = mix(color, tone(ROSE_COLORS[palette][2]) * (0.60 + 0.42 * np.clip(light, 0, 1))[..., None], 0.6 * edge)
            lit = smoothstep(-0.10, 0.80, lean + 0.2 * light)
            shine = tone(RIM_PALE) * ((0.06 + 0.55 * lit) * edge)[..., None]
            shine = shine + tone(RIM_WARM) * (0.16 * lit * smoothstep(0.55, 0.9, light))[..., None]
            parts.add(place, color, shine, PETAL_M)
    add_calyx(parts, size * (1.25 if bud else 0.95), matrix, rng, detail, 0.75 if bud else 0.45)
    return parts.sprite(detail, shadow=0.55, fold=FOLD_SHADOW)


def add_calyx(parts: Parts, size: float, matrix, rng: np.random.Generator, detail: float, rise: float) -> None:
    sun = unit(LIGHT)
    count = max(14, round(1.5 * size * detail))
    turn, down = np.meshgrid(np.linspace(0, TAU, 2 * count), np.linspace(0, math.pi, count), indexing="ij")
    knob = np.stack([0.13 * np.sin(down) * np.cos(turn), 0.13 * np.sin(down) * np.sin(turn), 0.16 * np.cos(down) - 0.02], -1)
    place = (size * knob).astype(np.float32) @ matrix
    lit = np.clip(0.1 + 0.8 * (surface_normals(place) @ sun), 0, 1)
    parts.add(place, mix(tone(LEAF_DARK), tone(LEAF_LIGHT), lit), 0.0, LEAF_M)
    t, v = np.meshgrid(np.linspace(0, 1, 2 * count, dtype=np.float32), np.linspace(-1, 1, max(8, count // 3), dtype=np.float32), indexing="ij")
    for number in range(SEPALS):
        angle = TAU * number / SEPALS + rng.normal(0, 0.15)
        bend = rng.uniform(0.8, 1.25)
        out = 0.10 + 0.50 * bend * t ** 1.1
        height = rise * (1.15 * t - 1.10 * bend * t ** 2.4) - 0.03
        wide = v * 0.095 * np.sin(math.pi * (0.08 + 0.91 * t)) ** 0.8
        local = np.stack([out * np.cos(angle) - wide * np.sin(angle), out * np.sin(angle) + wide * np.cos(angle), height + 0.4 * np.abs(wide)], -1)
        place = (size * local).astype(np.float32) @ matrix
        lit = np.clip(0.12 + 0.62 * np.abs(surface_normals(place) @ sun) + 0.15 * t, 0, 1)
        edge = smoothstep(0.75, 0.95, np.abs(v))
        parts.add(place, mix(tone(LEAF_DARK), tone(LEAF_LIGHT), lit), tone(RIM_WARM) * (0.16 * edge)[..., None], LEAF_M)


def build_leaf(spec, detail: float) -> Sprite:
    start, control, end, width, bright = spec
    length = 1.2 * math.dist(start, end)
    t = np.linspace(0, 1, round(2.2 * detail * length))
    v = np.linspace(-1, 1, round(4.5 * detail * width))
    line = bezier(start, control, end, t) - np.asarray(start, np.float32)
    side = sideways(line)
    teeth = 1 - 0.13 * ((11 * t) % 1.0) * smoothstep(0.08, 0.2, t)
    shape = width * np.sin(math.pi * t ** 0.75) ** 0.85 * teeth
    flat = line[:, None] + side[:, None] * (shape[:, None] * v)[..., None]
    branching = np.sin(math.pi * (6 * t[:, None] - 1.8 * np.abs(v)))
    vein = np.exp(-(v / 0.06) ** 2) + 0.45 * np.exp(-(branching / 0.18) ** 2)
    half = np.sign(v) * (side @ unit(LIGHT[:2]))[:, None]
    lit = np.clip(bright * (0.52 + 0.34 * half + 0.24 * vein), 0, 1)
    edge = smoothstep(0.86, 0.97, np.abs(v)) * smoothstep(0.1, 0.4, t)[:, None]
    parts = Parts()
    place = np.concatenate([flat, np.zeros((*flat.shape[:2], 1))], -1)
    parts.add(place, mix(tone(LEAF_DARK), tone(LEAF_LIGHT), lit), tone(RIM_WARM) * (0.30 * bright * edge)[..., None], LEAF_M)
    return parts.sprite(detail, shadow=0.45)


def satin(parts: Parts, flat, depth, shade, silk, edge, keep=None) -> None:
    lit = np.clip(shade * (0.80 + 0.26 * silk), 0, 1)
    color = mix(tone(RIBBON_DARK) * 0.8, tone(RIBBON_BODY), smoothstep(0.05, 0.50, lit))
    color = mix(color, tone(RIBBON_LIGHT), smoothstep(0.48, 0.95, lit))
    shine = tone(RIBBON_SHINE) * ((0.10 + 0.34 * shade) * edge + 0.26 * shade ** 4 * silk)[..., None]
    place = np.concatenate([flat, np.broadcast_to(depth, flat.shape[:2])[..., None]], -1)
    if keep is not None:
        place, color, shine = place[keep], color[keep], shine[keep]
    parts.add(place, color, shine, RIBBON_M)


def build_bow(detail: float) -> Sprite:
    parts = Parts()
    s = np.linspace(0, 1, round(900 * detail))
    v = np.linspace(-1, 1, round(100 * detail), dtype=np.float32)
    edge = np.broadcast_to(smoothstep(0.88, 0.96, np.abs(v)), (len(s), len(v)))
    for points, width, axis, offset in BOW_RINGS:
        spine = curve(points, s)
        size = width * (0.34 + 0.66 * np.sin(math.pi * s) ** 0.7)
        front = smoothstep(0.40, 0.56, s)
        shade = 0.52 + 0.42 * np.sin(math.pi * (1.6 * s + 0.1)) ** 2 - 0.30 * front + 0.10 * np.sin(9 * s + offset)
        shade = np.clip(shade * smoothstep(0.0, 0.18, np.minimum(s, 1 - s) + 0.04), 0, 1)
        flat = spine[:, None] + (size[:, None] * v)[..., None] * unit(axis)
        silk = 0.5 + 0.5 * np.sin(TAU * 1.2 * v[None] + 5 * s[:, None] + offset)
        satin(parts, flat, 2.5 - 1.5 * front[:, None], np.broadcast_to(shade[:, None], silk.shape), silk, edge)
    bulge = np.sin(math.pi * s)
    knot = np.stack([1.5 * np.sin(5 * s), -15 + 32 * s], -1)
    flat = knot[:, None] + ((15.0 - 3.0 * bulge)[:, None] * v)[..., None] * unit((1.0, 0.12))
    shade = np.clip(0.34 + 0.56 * bulge[:, None] ** 2 - 0.25 * v[None], 0, 1)
    satin(parts, flat, np.full((len(s), 1), 6.0), shade, np.full_like(shade, 0.5), edge)
    return parts.sprite(detail, shadow=0.5)


def polyline(points, a: np.ndarray):
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    corners = length / length[-1]
    return np.stack([np.interp(a, corners, points[:, 0]), np.interp(a, corners, points[:, 1])], -1), corners


def build_paper(spec, rng: np.random.Generator, detail: float) -> Sprite:
    outline, shade, pale, opacity, bright = spec
    points = np.asarray(outline, np.float32) - np.asarray(KNOT, np.float32)
    span = float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())
    far = float(np.linalg.norm(points, axis=1).max())
    rows, columns = (round(side * detail * SUPERSAMPLE * 1.0) for side in (far, span))
    t, a = np.meshgrid(np.linspace(0.02, 1, rows, dtype=np.float32), np.linspace(0, 1, columns, dtype=np.float32), indexing="ij")
    rim, corners = polyline(points, a[0])
    place = rim[None] * t[..., None]
    swell = 5.0 * np.sin(math.pi * t) * np.sin(TAU * 1.5 * a + rng.uniform(0, TAU))
    place = place + swell[..., None] * np.array([0.3, 0.1])
    facet = np.clip(np.searchsorted(corners, a[0], side="right") - 1, 0, len(corners) - 2)
    lean = (place @ unit(LIGHT[:2])) / far
    level = bright + rng.uniform(-0.17, 0.17, len(corners))[facet][None] + 0.26 * lean
    wash = np.sin(7 * a + 3.1 * t + rng.uniform(0, TAU)) + np.sin(15 * a - 4.3 * t + rng.uniform(0, TAU))
    level = level + 0.15 * smoothstep(0.3, 0.6, wash) - 0.14 * smoothstep(-0.3, -0.7, wash)
    line, glint = np.zeros_like(t), np.zeros_like(t)
    width = 0.95 / span
    for spot in corners[1:-1]:
        line += 0.8 * np.exp(-((a - spot) * t / width) ** 2)
        level += 0.16 * np.exp(-np.maximum(a - spot, 0) / 0.05) * (a > spot) * t
    for _ in range(PAPER_CREASES):
        spot, bend, begin = rng.uniform(0.05, 0.95), rng.normal(0, 0.10), rng.uniform(0.0, 0.35)
        offset = (a - spot - bend * (1 - t) ** 2) * np.maximum(t, 0.1)
        fade = smoothstep(begin + 0.6, begin + 0.25, t)
        line += 0.7 * fade * np.exp(-(offset / width) ** 2)
        glint += fade * np.exp(-((offset - 3.2 * width) / (2.2 * width)) ** 2)
        level += 0.12 * fade * np.exp(-np.maximum(offset, 0) / 0.04) * (offset > 0)
    cross = t - 0.62 - 0.35 * (a - 0.5)
    level += 0.10 * smoothstep(-0.004, 0.004, cross)
    glint += 0.45 * np.exp(-(cross / (1.4 / far)) ** 2)
    border = np.exp(-((1 - t) * far / 1.9) ** 2) + np.exp(-(np.minimum(a, 1 - a) * span * np.maximum(t, 0.2) / 1.6) ** 2)
    border = np.minimum(border, 1)
    level = np.clip(level, 0, 1)
    color = mix(tone(shade) * 0.72, tone(pale), level)
    color = mix(color, tone(PAPER_WARM) * (0.55 + 0.4 * level)[..., None], 0.55 * smoothstep(0.42, 0.05, t))
    color = mix(color, tone(PAPER_LINE), 0.75 * np.minimum(line, 1))
    lit = np.clip(0.30 + 0.9 * lean, 0, 1) * bright
    shine = tone(RIM_PALE) * ((0.16 + 0.95 * lit) * border + 0.30 * lit * np.minimum(glint, 1))[..., None]
    shine = shine + tone(RIM_WARM) * (0.30 * lit ** 2 * smoothstep(0.5, 1.0, t) * smoothstep(0.35, 0.8, level))[..., None]
    alpha = np.clip(opacity * (0.90 + 0.12 * level) + 0.2 * border, 0, 0.96)
    parts = Parts()
    parts.add(np.concatenate([place, np.zeros((*t.shape, 1), np.float32)], -1), color, shine, PAPER_M, alpha)
    return parts.sprite(detail)


def add_strip(parts: Parts, line, width, depth: float, dark, light, shine, kind: int, rows: int) -> None:
    side = sideways(line)
    v = np.linspace(-1, 1, rows, dtype=np.float32)
    flat = line[:, None] + side[:, None] * (width[:, None] * v)[..., None]
    toward = side @ unit(LIGHT[:2])
    lit = np.clip(0.42 + 0.55 * toward[:, None] * v, 0, 1) * np.sqrt(np.clip(1 - 0.75 * v ** 2, 0, 1))
    glint = smoothstep(0.50, 0.9, toward[:, None] * v) * np.asarray(shine)[:, None]
    place = np.concatenate([flat, np.full((*flat.shape[:2], 1), depth)], -1)
    parts.add(place, mix(tone(dark), tone(light), lit), tone(RIM_WARM) * glint[..., None], kind)


def build_stems(stems, detail: float) -> Sprite:
    parts = Parts()
    for number, (start, control, end, width) in enumerate(stems):
        start, control, end = (np.subtract(point, KNOT) for point in (start, control, end))
        t = np.linspace(0, 1, round(2.6 * detail * math.dist(start, end)))
        line = bezier(start, control, end, t)
        knots = np.exp(-((t - 0.60 - 0.06 * (number % 4)) / 0.02) ** 2)
        add_strip(parts, line, width * (1 - 0.2 * t) * (1 + 0.22 * knots), -0.2 * number, STEM_DARK, STEM_LIGHT,
                  0.30 * t, STEM_M, max(3, round(4 * width * detail)))
        if stems is LOWER_STEMS:
            turn = np.linspace(0, TAU, 36)[:, None] * np.ones(8)
            disc = np.stack([np.cos(turn), 0.5 * np.sin(turn), 0 * turn], -1) * np.linspace(0, 0.8 * width, 8)[:, None]
            parts.add(disc + (*end, 1), tone(STEM_LIGHT) * 1.1, tone(RIM_WARM) * 0.1, STEM_M)
    return parts.sprite(detail, shadow=0.35)


class Scene:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.k = width / (FRAME_WIDTH * VIEW_WIDTH)
        self.shift = np.array([width / 2, height / 2], np.float32) - np.array(CAMERA_CENTER, np.float32) * self.k
        self.detail = self.k * SPRITE_DETAIL
        self.roses = [build_rose(spec, i, self.detail) for i, spec in enumerate(ROSES)]
        self.buds = [build_rose(spec, i, self.detail, bud=True) for i, spec in enumerate(BUDS)]
        self.places = np.array([self._posed(spec[:2]) for spec in ROSES])
        papers = (*PAPER_BACK, *PAPER_FRONT, PAPER_SKIRT)
        papers = [build_paper(spec, np.random.default_rng((SEED, 40, i)), self.detail) for i, spec in enumerate(papers)]
        self.back, self.front, self.skirt = papers[:len(PAPER_BACK)], papers[len(PAPER_BACK):-1], papers[-1]
        self.stems, self.lower_stems = (build_stems(stems, self.detail) for stems in (STEMS, LOWER_STEMS))
        self.leaves = [build_leaf(spec, self.detail) for spec in LEAVES]
        self.bow = build_bow(self.detail)
        self.tails = [self._build_tail(spec) for spec in (RIGHT_TAIL, LEFT_TAIL)]
        self._build_sky(np.random.default_rng((SEED, 52)))

    def _world(self, left: int, right: int, top: int, bottom: int):
        x = ((np.arange(left, right) + 0.5 - self.shift[0]) / self.k).astype(np.float32)[None]
        return x, ((np.arange(top, bottom) + 0.5 - self.shift[1]) / self.k).astype(np.float32)[:, None]

    @staticmethod
    def _posed(place) -> np.ndarray:
        c, s = math.cos(BOUQUET_TILT), math.sin(BOUQUET_TILT)
        away = np.subtract(place, CAMERA_CENTER)
        return away @ np.array([[c, s], [-s, c]]) + CAMERA_CENTER + BOUQUET_SHIFT

    def _build_sky(self, rng: np.random.Generator) -> None:
        half = np.array([0.5, 0.5 * HEIGHT / WIDTH]) * FRAME_WIDTH * VIEW_WIDTH
        self.dots = CAMERA_CENTER + rng.uniform(-1, 1, (SKY_DOTS, 2)) * half
        self.dot_size = DOT_SIZE[0] + (DOT_SIZE[1] - DOT_SIZE[0]) * rng.random(SKY_DOTS) ** 3
        dim = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(TAU * rng.random(SKY_DOTS))) ** 2
        self.dot_light = 1.6 * dim * rng.uniform(0.25, 0.9, SKY_DOTS)
        self.dot_color = np.stack([tone(c) for c in DOT_COLORS])[rng.integers(0, 3, SKY_DOTS)]
        self.sparkle_rose = np.arange(SPARKLES) % len(ROSES)
        angle, far = rng.uniform(0, TAU, SPARKLES), rng.uniform(0.3, 1.25, SPARKLES)
        size = np.array([ROSES[i][2] for i in self.sparkle_rose])
        self.sparkle_offset = np.stack([np.cos(angle), np.sin(angle)], -1) * (far * size)[:, None]
        self.sparkle_light = (0.5 + 0.5 * np.cos(TAU * rng.random(SPARKLES))) ** SPARKLE_SHARPNESS
        self.sparkle_reach = SPARKLE_REACH[0] + (SPARKLE_REACH[1] - SPARKLE_REACH[0]) * rng.random(SPARKLES) ** 1.8

    def _build_tail(self, spec) -> Sprite:
        points, width, offset, (first, second, curl, gloss) = spec
        length = float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())
        s = np.linspace(0, 1, max(8, round(2.0 * self.k * length)), dtype=np.float32)
        spine = curve(points, s)
        bend = np.sin(first - RIBBON_WAVES * s) + 0.4 * np.sin(second - 1.8 * RIBBON_WAVES * s)
        bend = RIBBON_BEND * smoothstep(0.0, 0.5, s) * bend
        spine = spine + sideways(spine) * bend[:, None]
        side = sideways(spine)
        twist = RIBBON_TWIST * np.sin(TAU * 1.15 * s + offset + 0.55 * np.sin(curl - 4 * s))
        size = width * (0.45 + 0.55 * smoothstep(0.0, 0.30, s)) * (0.92 + 0.25 * s)
        v = np.linspace(-1, 1, max(8, round(4.0 * self.k * width)), dtype=np.float32)
        flat = spine[:, None] + side[:, None] * ((size * np.cos(twist))[:, None] * v)[..., None]
        depth = (size * np.sin(twist))[:, None] * v
        sun = unit(LIGHT)
        toward = np.cos(twist) * sun[2] - np.sin(twist) * (side @ sun[:2])
        shade = np.clip(0.30 + 0.78 * smoothstep(-0.10, 0.85, toward), 0, 1)[:, None] + 0.06 * v * np.sin(6 * s + offset)[:, None]
        silk = 0.5 + 0.5 * np.sin(TAU * 1.1 * v[None] + 7 * s[:, None] + gloss)
        edge = np.broadcast_to(smoothstep(0.86, 0.95, np.abs(v)), silk.shape)
        keep = s[:, None] < 0.995 - RIBBON_FORK * (1 - np.abs(v))
        parts = Parts()
        satin(parts, flat, depth, np.clip(shade, 0, 1.1), silk, edge, keep)
        return parts.sprite(self.k, shadow=0.35)

    def stamp(self, sprite: Sprite, place, angle: float = 0.0, sheen: float = 0.0,
              fade: float = 1.0, posed: bool = True) -> None:
        corners = np.array([[x, y] for x in (sprite.low[0], sprite.high[0]) for y in (sprite.low[1], sprite.high[1])])
        if posed:
            place, angle = self._posed(place), angle + BOUQUET_TILT
        c, s = math.cos(angle), math.sin(angle)
        turned = np.stack([c * corners[:, 0] - s * corners[:, 1], s * corners[:, 0] + c * corners[:, 1]], -1)
        origin = np.asarray(place, np.float32) * self.k + self.shift
        low = np.floor(origin + (turned.min(axis=0) - 1) * self.k).astype(np.int64)
        high = np.ceil(origin + (turned.max(axis=0) + 1) * self.k).astype(np.int64)
        left, top = max(0, low[0]), max(0, low[1])
        right, bottom = min(self.width, high[0]), min(self.height, high[1])
        if left >= right or top >= bottom:
            return
        x = ((np.arange(left, right) + 0.5 - origin[0]) / self.k).astype(np.float32)[None]
        y = ((np.arange(top, bottom) + 0.5 - origin[1]) / self.k).astype(np.float32)[:, None]
        sx, sy = c * x + s * y, -s * x + c * y
        sx, sy = (sx - sprite.low[0]) * sprite.detail - 0.5, (sy - sprite.low[1]) * sprite.detail - 0.5
        inside = np.flatnonzero((sx >= 0) & (sy >= 0) & (sx < sprite.width - 1) & (sy < sprite.height - 1))
        sx, sy = sx.ravel()[inside], sy.ravel()[inside]
        ix, iy = sx.astype(np.int64), sy.astype(np.int64)
        base = iy * sprite.width + ix
        image = sprite.image
        seen = sprite.seen.take(base)
        base, inside = base[seen], inside[seen]
        fx, fy = (sx - ix)[seen, None].astype(np.float32), (sy - iy)[seen, None].astype(np.float32)
        value = image.take(base, axis=0)
        value += (image.take(base + 1, axis=0) - value) * fx
        lower = image.take(base + sprite.width, axis=0)
        lower += (image.take(base + sprite.width + 1, axis=0) - lower) * fx
        lower -= value
        lower *= fy
        value += lower
        if fade != 1:
            value *= np.float32(fade)
        columns = right - left
        row, col = inside // columns + top, inside % columns + left
        target = row * self.width + col
        ripple = np.sin(sheen + (0.9 * col + 1.6 * row) / (self.k * 84.0)).astype(np.float32)
        shimmer = 1 + SHEEN_DEPTH * ripple
        result = self.image.take(target, axis=0)
        result *= 1 - value[:, 6:]
        result += value[:, :3]
        result += value[:, 3:6] * shimmer[:, None]
        self.image[target] = result
        kind = sprite.kind[base + (fx[:, 0] > 0.5) + sprite.width * (fy[:, 0] > 0.5)]
        shown = (fade > 0.4) & (kind > 0)
        self.kind[target[shown]] = kind[shown]

    def _spots(self, places, radii, lights, colors) -> None:
        colors = np.broadcast_to(colors, (len(places), 3))
        for (x, y), radius, light, color in zip(np.asarray(places) * self.k + self.shift, radii, lights, colors):
            radius = max(0.75, radius * self.k)
            reach = math.ceil(2.6 * radius)
            left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
            top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
            if left >= right or top >= bottom or light < 0.02:
                continue
            gx = np.exp(-((np.arange(left, right) + 0.5 - x) / radius) ** 2)
            gy = np.exp(-((np.arange(top, bottom) + 0.5 - y) / radius) ** 2)
            spot = (light * gy[:, None] * gx).ravel().astype(np.float32)
            target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()
            self.image[target] += spot[:, None] * color.astype(np.float32)
            self.kind[target[spot > 0.08]] = SPARK_M

    def _star(self, place, size: float, light: float) -> None:
        x, y = np.asarray(place) * self.k + self.shift
        arm = size * self.k * (0.50 + 0.50 * min(light, 1.2))
        reach = math.ceil(1.5 * arm)
        left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
        top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
        if left >= right or top >= bottom or light < 0.03:
            return
        dx = np.abs(np.arange(left, right) + 0.5 - x)[None]
        dy = np.abs(np.arange(top, bottom) + 0.5 - y)[:, None]
        thick = max(0.6, STAR_THIN * self.k)
        cross = np.exp(-(dy / (thick * np.maximum(0.45, 1.5 - dx / arm))) ** 2 - (dx / (0.60 * arm)) ** 2)
        cross = cross + np.exp(-(dx / (thick * np.maximum(0.45, 1.5 - dy / arm))) ** 2 - (dy / (0.72 * arm)) ** 2)
        far = dx ** 2 + dy ** 2
        core = 0.9 * np.exp(-far / (0.11 * arm + 1.2) ** 2)
        halo = (0.20 * light * np.exp(-far / (0.32 * arm) ** 2)).ravel().astype(np.float32)
        target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()
        glow = (light * (cross + core)).ravel().astype(np.float32)
        self.image[target] += glow[:, None] * tone(STAR_COLOR) + halo[:, None] * tone(STAR_WARM)
        self.kind[target[glow > 0.22]] = SPARK_M

    def render(self):
        self.image = np.zeros((self.width * self.height, 3), np.float32)
        self.kind = np.zeros(self.width * self.height, np.uint8)
        self._sky()
        self._petals(BACK_PETALS)
        self.stamp(self.lower_stems, KNOT, sheen=SHEEN)
        self.stamp(self.skirt, KNOT, sheen=SHEEN)
        self._paper(self.back, 0)
        self.stamp(self.stems, KNOT, sheen=SHEEN)
        self._flowers()
        self._paper(self.front, len(self.back))
        for tail in self.tails:
            self.stamp(tail, KNOT)
        self.stamp(self.bow, KNOT, BOW_TILT, sheen=SHEEN)
        self._dapple()
        for place, light, size in zip(self.places[self.sparkle_rose] + self.sparkle_offset, self.sparkle_light, self.sparkle_reach):
            self._star(place, size, SPARKLE_LIGHT * light)
        self._petals(FRONT_PETALS)
        return self.image.reshape(self.height, self.width, 3), self.kind.reshape(self.height, self.width)

    def _sky(self) -> None:
        self._spots(self.dots, 0.62 * self.dot_size, self.dot_light, self.dot_color)
        for x, y, size, light in SKY_STARS:
            self._star((x, y), size, STAR_LIGHT * light)

    def _paper(self, papers, first: int) -> None:
        for i, paper in enumerate(papers, first):
            self.stamp(paper, KNOT, PAPER_TILTS[i], sheen=SHEEN - i)

    def _flowers(self) -> None:
        for leaf, spec, tilt in zip(self.leaves, LEAVES, LEAF_TILTS):
            self.stamp(leaf, spec[0], tilt, sheen=SHEEN)
        for bud, spec in zip(self.buds, BUDS):
            self.stamp(bud, spec[:2], spec[8], sheen=SHEEN)
        for rose, spec in zip(self.roses, ROSES):
            lift = 0.42 * spec[2] * unit((spec[3], spec[4], 1.0))[:2]
            self.stamp(rose, spec[:2] - lift, spec[8], sheen=SHEEN)

    def _dapple(self) -> None:
        step = 4
        x, y = self._world(0, self.width, 0, self.height)
        x, y = x[:, ::step], y[::step]
        along = (0.80 * x + 0.60 * y) / DAPPLE_WIDTH + DAPPLE_SHIFT[0] + 0.8 * np.sin(y / 150 + DAPPLE_SHIFT[1]) + 0.5 * np.sin(x / 110 - y / 190)
        sun = 1 - DAPPLE_DEPTH * (1 - smoothstep(-0.65, 0.25, np.sin(along)))
        tint = mix(np.array(DAPPLE_SHADE, np.float32), np.array(DAPPLE_SUN, np.float32), sun).reshape(-1, 3).astype(np.float32)
        lit = np.flatnonzero((self.kind > NONE_M) & (self.kind < SPARK_M))
        self.image[lit] *= tint[lit // self.width // step * sun.shape[1] + lit % self.width // step]

    def _petals(self, petals) -> None:
        for number, (spot, size, pose, light, fade, palette) in enumerate(petals):
            place, reach = np.asarray(spot) * self.k + self.shift, 1.2 * size * self.k
            if np.any(place < -reach) or np.any(place > np.array([self.width, self.height]) + reach):
                continue
            wave = np.random.default_rng((SEED, 51, len(petals), number)).uniform(0, TAU, 2)
            count = max(12, round(2.8 * size * self.k))
            u, v = np.meshgrid(np.linspace(0.02, 1, count, dtype=np.float32), np.linspace(-1, 1, count, dtype=np.float32), indexing="ij")
            wide = 0.62 * u ** 0.62 * np.sqrt(np.clip(1.01 - u ** 5, 0, 1)) * PETAL_SLIM
            ripple = np.sin(5 * v + wave[0]) + 0.6 * np.sin(11 * v + wave[1])
            local = np.stack([u * (1 - 0.08 * v ** 2) + 0.018 * ripple * u ** 6 - 0.55, v * wide,
                              0.42 * u ** 1.8 + 0.26 * v ** 2 * u + 0.02 * ripple * u ** 3 - 0.15], -1)
            place = local @ facing(*pose) * np.float32(size)
            level = light * (0.40 + 0.72 * np.clip(surface_normals(place) @ unit(LIGHT), 0, 1)) + 0.12 * u
            edge = np.maximum(smoothstep(0.93, 0.985, u), smoothstep(0.91, 0.98, np.abs(v)) * smoothstep(0.2, 0.5, u))
            color = rose_color(u, v, level, 0.30 * smoothstep(0.45, 0.0, u), palette)
            shine = tone(RIM_PALE) * (light * (0.14 * u ** 2 + 0.50 * edge))[..., None]
            parts = Parts()
            parts.add(place, color, shine, PETAL_M)
            self.stamp(parts.sprite(self.k), spot, fade=fade, posed=False)


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(pygame.font.match_font(FONT_NAMES, bold=bold), size)


class Painter:
    def __init__(self, width: int, height: int, cache_dir: Path | None = None):
        self.size = (width, height)
        self.k = width / WIDTH
        self.canvas = pygame.Surface(self.size, 0, 32)
        size = max(5, round(CHAR_SIZE * self.k))
        font = load_font(size, BOLD)
        self.cell_w = font.size("0")[0]
        self.cell_h = max(1, round(size * LINE_HEIGHT))
        self.cols, self.rows = width // self.cell_w, height // self.cell_h
        self.grid_size = (self.cols * self.cell_w, self.rows * self.cell_h)
        self.hud_font = load_font(max(11, round(HUD_SIZE * self.k)))

        # --- кэп разрешения сцены ---
        sw = self.cols * CELL_SAMPLES[0]
        sh = self.rows * CELL_SAMPLES[1]
        if sw * sh > MAX_SAMPLE_PIXELS:
            f = math.sqrt(MAX_SAMPLE_PIXELS / (sw * sh))
            sw, sh = max(1, int(sw * f)), max(1, int(sh * f))
        self.sample = (sw, sh)

        self.scene = Scene(self.sample[0], round(self.sample[0] * self.grid_size[1] / self.grid_size[0]))
        self._build_atlas(font)
        self._build_letters()
        self._build_bloom()

        # --- кэш ---
        self.cache_dir = cache_dir or Path(os.environ.get("TMPDIR", ".")) / "starlit_roses_cache"
        try:
            self.cache_dir.mkdir(exist_ok=True, parents=True)
        except Exception:
            self.cache_dir = Path(".")

    def cache_key(self) -> str:
        h = hashlib.md5()
        h.update(f"{self.size}|{SEED}|{SUPERSAMPLE}|{SPRITE_DETAIL}|{CELL_SAMPLES}|{SKY_DOTS}|{SPARKLES}|{WIDTH}".encode())
        try:
            h.update(Path(__file__).read_bytes())
        except Exception:
            pass
        return h.hexdigest()[:16]

    def _build_atlas(self, font: pygame.font.Font) -> None:
        self.chars = sorted(set(" " + "".join(WORDS.values()) + PAPER_STROKES + EDGE_CHARS))
        self.blank = self.chars.index(" ")
        self.atlas = np.zeros((len(self.chars), self.cell_w, self.cell_h), np.uint32)
        shapes = np.zeros((len(self.chars), CELL_SAMPLES[0] * CELL_SAMPLES[1]), np.float32)
        for i, char in enumerate(self.chars):
            cell = pygame.Surface((self.cell_w, self.cell_h), 0, 32)
            glyph = font.render(char, True, (255, 255, 255))
            cell.blit(glyph, (0, (self.cell_h - glyph.get_height()) // 2))
            self.atlas[i] = pygame.surfarray.array3d(cell)[:, :, 0].astype(np.uint32) * 0x010101
            small = pygame.transform.smoothscale(cell, CELL_SAMPLES)
            shapes[i] = pygame.surfarray.array3d(small)[:, :, 0].T.ravel() / 255.0
        self.edge_codes = np.array([self.chars.index(char) for char in dict.fromkeys(EDGE_CHARS)])
        shapes = shapes[self.edge_codes]
        shapes = shapes - shapes.mean(axis=1, keepdims=True)
        self.edge_shapes = (shapes / np.maximum(np.linalg.norm(shapes, axis=1, keepdims=True), 1e-6)).T

    def _build_letters(self) -> None:
        row, col = np.mgrid[0:self.rows, 0:self.cols]
        self.letters = np.full((SPARK_M + 1, self.rows, self.cols), self.blank, np.int64)
        for kind, word in WORDS.items():
            codes = np.array([self.chars.index(char) for char in word])
            self.letters[kind] = codes[(col + 5 * row) % len(word)]
        x = (col + 0.5) * self.scene.width / self.cols / self.scene.k - self.scene.shift[0] / self.scene.k - KNOT[0]
        y = (row + 0.5) * self.scene.height / self.rows / self.scene.k - self.scene.shift[1] / self.scene.k - KNOT[1] - 6
        slope = x / np.where(np.abs(y) < 1, 1, y)
        strokes = np.array([self.chars.index(char) for char in PAPER_STROKES])
        self.letters[PAPER_M] = strokes[np.where(slope > 0.35, 0, np.where(slope < -0.35, 2, 1))]

    def _build_bloom(self) -> None:
        self.shrink = max(1, round(BLOOM_SCALE * self.scene.width / WIDTH))
        self.small = tuple(math.ceil(side / self.shrink) for side in (self.scene.height, self.scene.width))
        self.lerp = []
        for full, small in zip((self.scene.height, self.scene.width), self.small):
            place = np.clip((np.arange(full) + 0.5) / self.shrink - 0.5, 0, small - 1)
            low = np.minimum(place.astype(np.int64), small - 2)
            self.lerp.append((low, (place - low).astype(np.float32)))

    def _bloom(self, image: np.ndarray) -> np.ndarray:
        rows, cols = self.small
        h, w = image.shape[:2]
        sh, sw = rows * self.shrink, cols * self.shrink
        if h < sh or w < sw:
            padded = np.zeros((sh, sw, 3), np.float32)
            padded[:h, :w] = np.minimum(image, BLOOM_CEILING)
            image = padded
        else:
            image = np.minimum(image[:sh, :sw], BLOOM_CEILING)
        small = image.reshape(rows, self.shrink, cols, self.shrink, 3).mean(axis=(1, 3))
        peak = small.max(axis=2, keepdims=True)
        bright = small * np.clip((peak - BLOOM_THRESHOLD) / (1 - BLOOM_THRESHOLD), 0, 1)
        glow = sum(
            gain * soft_blur(
                bright,
                max(1, round(radius * self.scene.width / WIDTH * BLOOM_SCALE / self.shrink))
            )
            for radius, gain in zip(BLOOM_RADII, BLOOM_GAINS)
        )
        glow = np.maximum(glow * np.array(BLOOM_TINT, np.float32) * GLOW_INTENSITY - 0.003, 0)
        (low, part), (left, share) = self.lerp
        glow = glow[low] * (1 - part)[:, None, None] + glow[low + 1] * part[:, None, None]
        return glow[:, left] * (1 - share)[None, :, None] + glow[:, left + 1] * share[None, :, None]

    def _cells(self, image: np.ndarray, kind: np.ndarray):
        across, down = CELL_SAMPLES
        if image.shape[:2] != self.sample[::-1]:
            surface = pygame.surfarray.make_surface((np.clip(image, 0, 1) * 255).astype(np.uint8).transpose(1, 0, 2))
            surface = pygame.transform.scale(surface, self.sample)
            image = pygame.surfarray.array3d(surface).transpose(1, 0, 2).astype(np.float32) / 255.0
        blocks = image.reshape(self.rows, down, self.cols, across, 3).transpose(0, 2, 1, 3, 4)
        row = ((np.arange(self.sample[1]) + 0.5) * kind.shape[0] / self.sample[1]).astype(np.int64)
        col = ((np.arange(self.sample[0]) + 0.5) * kind.shape[1] / self.sample[0]).astype(np.int64)
        kind = kind[row[:, None], col].reshape(self.rows, down, self.cols, across).max(axis=(1, 3))
        return blocks.reshape(self.rows, self.cols, down * across, 3), kind

    def _characters(self, blocks: np.ndarray, kind: np.ndarray):
        color = blocks.mean(axis=2)
        char = np.take_along_axis(self.letters, kind[None].astype(np.int64), axis=0)[0]
        char[color.max(axis=2) < DARKEST_LETTER] = self.blank
        level = np.maximum(color @ LUMA, 1e-4)
        if SHARPNESS > 0:
            around = box_blur(level, 1, 0)
            color = color * np.clip(1 + SHARPNESS * (1 - around / level), 0.65, 1.5)[..., None]
        front = self._expose(color)
        back = front * CELL_FILL
        light = blocks @ LUMA
        low, high = light.min(axis=2), light.max(axis=2)
        edge = np.flatnonzero(((high - low) > np.maximum(EDGE_CONTRAST, EDGE_SHARE * high)).ravel())
        block, light = blocks.reshape(-1, *blocks.shape[2:])[edge], light.reshape(-1, light.shape[2])[edge]
        low, high = low.ravel()[edge, None], high.ravel()[edge, None]
        share = (light - low) / (high - low)
        match = (share - share.mean(axis=1, keepdims=True)) @ self.edge_shapes
        star = kind.ravel()[edge] == SPARK_M
        char.reshape(-1)[edge] = np.where(star, char.ravel()[edge], self.edge_codes[np.argmax(match, axis=1)])
        bright = (block * (share ** 2)[..., None]).sum(axis=1) / (share ** 2).sum(axis=1, keepdims=True)
        dark = (block * ((1 - share) ** 2)[..., None]).sum(axis=1) / ((1 - share) ** 2).sum(axis=1, keepdims=True)
        front.reshape(-1, 3)[edge] = self._expose(bright * EDGE_LIGHT)
        back.reshape(-1, 3)[edge] = self._expose(dark + (block.mean(axis=1) - dark) * EDGE_FILL) * CELL_FILL
        return char, front, back

    @staticmethod
    def _expose(color: np.ndarray) -> np.ndarray:
        color = color * BRIGHTNESS
        peak = np.maximum(color.max(axis=-1, keepdims=True), 1e-6)
        shown = np.where(peak > 0.75, 1 - 0.25 * np.exp(-(np.maximum(peak, 0.75) - 0.75) / 0.25), peak)
        soft = np.where(color > 0.75, 1 - 0.25 * np.exp(-(np.maximum(color, 0.75) - 0.75) / 0.25), color)
        return 0.5 * (color * (shown / peak) + soft)

    def _layer(self, color: np.ndarray) -> pygame.Surface:
        pixels = (np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.scale(pygame.surfarray.make_surface(pixels), self.grid_size).convert(self.canvas)

    def _render(self) -> pygame.Surface:
        image, kind = self.scene.render()
        glow = self._bloom(image)
        image += GLOW_TINT * glow
        char, front, back = self._characters(*self._cells(image, kind))

        ink = self.atlas[char.T].transpose(0, 2, 1, 3).reshape(self.grid_size)
        mask = pygame.Surface(self.grid_size, 0, 32)
        pygame.surfarray.blit_array(mask, ink)

        letters = self._layer(front)
        letters.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        pygame.surfarray.blit_array(mask, 0xFFFFFF - ink)
        ground = self._layer(back)
        ground.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        letters.blit(ground, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        light = pygame.surfarray.make_surface((np.clip(glow, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2))
        self.canvas.fill(BACKGROUND)
        self.canvas.blit(pygame.transform.scale(light, self.grid_size), (0, 0))
        self.canvas.blit(letters, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        self._draw_hud(int((char != self.blank).sum()))
        return self.canvas

    def draw(self) -> pygame.Surface:
        key = self.cache_key()
        path = self.cache_dir / f"frame_{key}.png"
        if path.exists():
            try:
                surf = pygame.image.load(str(path))
                if self.canvas.get_flags() & pygame.SRCALPHA:
                    return surf.convert_alpha()
                return surf.convert()
            except Exception:
                pass
        surf = self._render()
        try:
            pygame.image.save(surf, str(path))
        except Exception:
            pass
        return surf

    def _draw_hud(self, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 (f"bloom 100%   petals {len(BACK_PETALS) + len(FRONT_PETALS)}", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        for i, (text, color) in enumerate(lines):
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))


def show(image: pygame.Surface) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / image.get_width(), desk_h * 0.88 / image.get_height())
    size = (round(image.get_width() * fit), round(image.get_height() * fit))
    window = pygame.display.set_mode(size)
    scaled = pygame.transform.smoothscale(image, size)
    window.blit(scaled, (0, 0))
    pygame.display.flip()
    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return


def _progress_screen(msg: str, progress: float, font: pygame.font.Font, screen: pygame.Surface) -> None:
    screen.fill((0, 0, 0))
    w, h = screen.get_size()
    text = font.render(msg, True, (220, 220, 220))
    screen.blit(text, (20, 20))
    bar_w = w - 40
    pygame.draw.rect(screen, (50, 50, 50), (20, 70, bar_w, 14))
    pygame.draw.rect(screen, (255, 120, 200), (20, 70, int(bar_w * max(0.0, min(1.0, progress))), 14))
    pct = font.render(f"{int(progress * 100)}%", True, (200, 200, 200))
    screen.blit(pct, (20, 92))
    pygame.display.flip()


def main() -> None:
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    pygame.init()

    prog_w, prog_h = (360, 640) if _MOBILE else (540, 320)
    screen = pygame.display.set_mode((prog_w, prog_h))
    pygame.display.set_caption("Starlit Roses")
    font = load_font(20, True)
    _progress_screen("Rendering...", 0.0, font, screen)

    result: dict = {}

    def worker() -> None:
        try:
            painter = Painter(WIDTH, HEIGHT)
            result["image"] = painter.draw()
        except Exception as exc:  # noqa: BLE001
            result["error"] = exc

    th = threading.Thread(target=worker, daemon=True)
    th.start()

    start = time.time()
    while th.is_alive():
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit(0)
        elapsed = time.time() - start
        p = 1.0 - 1.0 / (1.0 + elapsed / 2.0)
        _progress_screen("Rendering...", min(0.95, p), font, screen)
        time.sleep(0.05)

    if "error" in result:
        raise result["error"]

    image = result["image"]
    path = Path(__file__).with_suffix(".png")
    try:
        pygame.image.save(image, str(path))
        print(f"Saved: {path}")
    except Exception as exc:
        print(f"Save failed: {exc}")

    show(image)
    pygame.quit()


if __name__ == "__main__":
    main()