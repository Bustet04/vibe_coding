# entities/tiles.py
import csv
import random
import pygame
from pathlib import Path
from settings import (
    TILE_SIZE,
    TILE_COLOR,        # nur für Fallback-Renderer
    ISLAND_GRASS,
    ISLAND_DIRT,
    ISLAND_SHADOW,
)

# ---------- CSV laden ----------
def ensure_default_level(path: Path):
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    demo = [['.'] * 60 for _ in range(6)]
    demo.append(['#'] * 60)
    demo.append(['#'] * 60)
    demo[3][6] = 'P'
    demo[6][50] = 'G'
    with open(path, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerows(demo)

def load_level_csv(path: Path):
    ensure_default_level(path)
    grid = []
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.reader(f):
            grid.append([cell.strip() for cell in row])
    return grid

# ---------- Helpers für Oberflächen/Spans ----------
def _select_surface_tiles(tiles):
    if not tiles:
        return []
    coords = {(t.x, t.y) for t in tiles}
    return [t for t in tiles if (t.x, t.y - TILE_SIZE) not in coords]

def _merge_horizontal_spans(tiles):
    if not tiles:
        return []
    rows = {}
    for r in tiles:
        rows.setdefault(r.y, []).append(r)
    spans = []
    for _, rects in rows.items():
        rects.sort(key=lambda r: r.x)
        cur = rects[0].copy()
        for r in rects[1:]:
            if r.x == cur.right and r.y == cur.y:
                cur.width += r.width
            else:
                spans.append(cur)
                cur = r.copy()
        spans.append(cur)
    return spans

# ---------- Tiles/Kollision + Spawn + Goals (mit Ziel-Snapping) ----------
def build_tiles(grid):
    tiles: list[pygame.Rect] = []
    player_spawn = (64, 0)
    goal_columns: list[int] = []  # x-Spalten mit 'G' (in Tile-Koords)

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            wx, wy = x * TILE_SIZE, y * TILE_SIZE
            if ch == '#':
                tiles.append(pygame.Rect(wx, wy, TILE_SIZE, TILE_SIZE))
            elif ch.upper() == 'P':
                player_spawn = (wx, wy - 8)
            elif ch.upper() == 'G':
                goal_columns.append(x)

    # Ziele auf die jeweilige Oberfläche der Spalte „snappen“
    goals: list[pygame.Rect] = []
    surface_tiles = _select_surface_tiles(tiles)
    # Map: Spalte (Tile-X) -> oberste Oberfläche-Y (Pixel)
    top_y_by_col = {}
    for t in surface_tiles:
        col = t.x // TILE_SIZE
        top_y_by_col[col] = min(top_y_by_col.get(col, t.y), t.y)

    for col in goal_columns:
        if col in top_y_by_col:
            gx = col * TILE_SIZE + TILE_SIZE // 2 - 6
            gy = top_y_by_col[col] - TILE_SIZE   # Flagge auf der Oberfläche
            goals.append(pygame.Rect(gx, gy, 12, TILE_SIZE))
        # wenn keine Oberfläche in der Spalte existiert: Ziel ignorieren

    return tiles, player_spawn, goals

# ---------- (Fallback) einfache Rechtecke ----------
def draw_tiles(screen, camera, tiles):
    for t in tiles:
        pygame.draw.rect(screen, TILE_COLOR, camera.world_to_screen(t))

# ---------- Pixel-Insel Rendering (nur Oberflächen zeichnen) ----------
def _seed_for_span(span: pygame.Rect) -> int:
    return (span.x * 73856093) ^ (span.y * 19349663) ^ (span.w * 83492791)

def _darker(c, f=0.75):
    r, g, b = c[:3]
    return (int(r*f), int(g*f), int(b*f)) if len(c) == 3 else (int(r*f), int(g*f), int(b*f), c[3])

def _lighter(c, f=1.15):
    r, g, b = c[:3]
    return (min(255, int(r*f)), min(255, int(g*f)), min(255, int(b*f))) if len(c) == 3 else (min(255, int(r*f)), min(255, int(g*f)), min(255, int(b*f)), c[3])

def _draw_shadow(screen, x: int, y: int, w: int, h: int):
    sh_w = int(w * 1.1)
    sh_h = int(h * 0.7)
    sh = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, ISLAND_SHADOW, sh.get_rect())
    screen.blit(sh, (x - int(w * 0.05), y + h - int(h * 0.15)))

def _draw_pixel_grass(screen, rx: int, ry: int, rw: int, lip_h: int, rng: random.Random):
    pygame.draw.rect(screen, ISLAND_GRASS, (rx, ry, rw, lip_h))
    pygame.draw.rect(screen, _darker(ISLAND_GRASS, 0.85), (rx, ry + lip_h - 2, rw, 2))
    step = max(4, TILE_SIZE // 3)
    for px in range(rx, rx + rw, step):
        tooth_w = rng.randrange(max(1, step//2), step)
        tooth_h = rng.randrange(2, 6)
        pygame.draw.rect(screen, ISLAND_GRASS, (px, ry + lip_h - 1, tooth_w, tooth_h))

def _draw_pixel_dirt_body(screen, rx: int, ry: int, rw: int, rh: int, rng: random.Random):
    depth = max(rh * 2, TILE_SIZE * 3)
    tip_x = int(rx + rw // 2)
    tip_y = int(ry + depth)
    top_left  = (rx, ry)
    top_right = (rx + rw, ry)
    body_poly = [top_left, top_right, (tip_x + rw//8, tip_y), (tip_x - rw//8, tip_y)]
    pygame.draw.polygon(screen, ISLAND_DIRT, body_poly)
    pygame.draw.polygon(screen, _darker(ISLAND_DIRT, 0.8), [top_left, (tip_x - rw//8, tip_y), (rx + rw//4, ry)])
    pygame.draw.polygon(screen, _lighter(ISLAND_DIRT, 1.1), [top_right, (tip_x + rw//8, tip_y), (rx + rw - rw//4, ry)])
    block_h = max(1, TILE_SIZE // 2)
    rows = max(2, depth // block_h)
    for row in range(1, rows):
        y = ry + row * block_h
        shrink = int((row / (rows + 1)) * (rw * 0.35))
        x0 = rx + shrink // 2
        x1 = rx + rw - shrink // 2
        x = x0
        while x < x1:
            bw = rng.randrange(max(1, TILE_SIZE // 2), max(2, TILE_SIZE))
            if random.random() < 0.65:
                color = _darker(ISLAND_DIRT, 0.9) if random.random() < 0.5 else _darker(ISLAND_DIRT, 0.8)
                pygame.draw.rect(screen, color, (x, y, min(bw, x1 - x), 2))
            x += bw

def _draw_island_span(screen, camera, span: pygame.Rect):
    rng = random.Random(_seed_for_span(span))
    rx = int(span.x - camera.x); ry = int(span.y - camera.y)
    rw = int(span.w); rh = int(span.h)
    _draw_shadow(screen, rx, ry, rw, rh)
    lip_h = max(6, int(TILE_SIZE * 0.35))
    _draw_pixel_grass(screen, rx, ry, rw, lip_h, rng)
    _draw_pixel_dirt_body(screen, rx, ry + lip_h - 1, rw, rh - lip_h + 1, rng)

def draw_tiles_islands(screen, camera, tiles):
    surface_tiles = _select_surface_tiles(tiles)
    spans = _merge_horizontal_spans(surface_tiles)
    for s in spans:
        _draw_island_span(screen, camera, s)
