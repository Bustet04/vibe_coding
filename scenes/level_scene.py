# scenes/level_scene.py
import random
import pygame

# Optional schönerer Text
try:
    import pygame.freetype as freetype
    HAS_FREETYPE = True
except Exception:
    HAS_FREETYPE = False

from settings import (
    WIDTH, HEIGHT,
    BG_TOP, BG_BOTTOM,
    LEVELS, CLOUD_COLOR
)
from core.scene import Scene
from core.camera import Camera
from core.utils import vertical_gradient
from entities.player import Player
from entities.tiles import load_level_csv, build_tiles, draw_tiles_islands


class LevelScene(Scene):
    """
    Spielszene mit Start/Respawn, Ziel und automatischem Levelwechsel.
    LEVEL_ORDER bestimmt die Levelreihenfolge.
    """
    LEVEL_ORDER = [
        "level1.csv",
        "level2.csv",
        "level3.csv",
        "level4.csv",
        "level5.csv",
        "level6.csv",
    ]

    def __init__(self, game, level_index: int = 0):
        super().__init__(game)
        self.level_index = level_index
        self.level_name = self.LEVEL_ORDER[self.level_index]

    def enter(self):
        # ---------- Himmel & Wolken ----------
        self.sky = vertical_gradient(WIDTH, HEIGHT, BG_TOP, BG_BOTTOM)
        self.cloud_layers: list[tuple[pygame.Surface, float]] = []
        rng = random.Random(42)
        for factor, density in [(0.15, 8), (0.25, 12), (0.45, 16)]:
            layer = pygame.Surface((WIDTH * 2, HEIGHT), pygame.SRCALPHA)
            for _ in range(density):
                x = rng.randrange(0, layer.get_width())
                y = rng.randrange(0, int(HEIGHT * 0.7))
                w = rng.randrange(90, 180)
                h = rng.randrange(30, 70)
                cloud = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.ellipse(cloud, CLOUD_COLOR, cloud.get_rect())
                layer.blit(cloud, (x, y))
            self.cloud_layers.append((layer, factor))

        # ---------- Level laden (CSV) ----------
        grid = load_level_csv(LEVELS / self.level_name)
        self.tiles, self.spawn, self.goals = build_tiles(grid)  # goals: Liste von Rects

        # ---------- Player/Kamera/Systeme ----------
        self.player = Player(*self.spawn)
        self.camera = Camera(WIDTH, HEIGHT)

        # Death-Y ein Stück unter den tiefsten Tiles
        deepest = max((t.bottom for t in self.tiles), default=HEIGHT)
        self.death_y = deepest + 6 * 24  # ~6 Tiles darunter

        # Partikel (optional)
        try:
            from systems.particles import ParticleSystem
            self.particles = ParticleSystem()
        except Exception:
            class _Dummy:
                def emit_dust(self, *a, **k): pass
                def update(self, dt): pass
                def draw(self, s, c): pass
            self.particles = _Dummy()

        # HUD
        if HAS_FREETYPE:
            self.font = freetype.SysFont("Segoe UI", 18)
        else:
            self.font = pygame.font.SysFont(None, 20)

        # Status
        self.clearing = False
        self.clear_timer = 0.0

    def handle_event(self, e): pass

    def _respawn(self):
        self.player.rect.topleft = (int(self.spawn[0]), int(self.spawn[1]))
        self.player.vx = 0.0
        self.player.vy = 0.0

    def _reached_goal(self) -> bool:
        return any(self.player.rect.colliderect(g) for g in self.goals)

    def _advance_level(self):
        next_idx = self.level_index + 1
        if next_idx < len(self.LEVEL_ORDER):
            self.game.replace(LevelScene(self.game, next_idx))
        else:
            # nach letztem Level wieder bei 1 starten (oder Menü)
            self.game.replace(LevelScene(self.game, 0))

    def update(self, dt: float):
        prev_ground = self.player.on_ground
        prev_vy = self.player.vy

        self.player.handle_input()
        self.player.update(dt, self.tiles)

        # Landungseffekte
        if (not prev_ground) and self.player.on_ground and prev_vy > 300:
            self.particles.emit_dust(self.player.rect.centerx, self.player.rect.bottom, n=8)
            self.camera.add_shake(amp=3, time=0.06)

        # Sturz -> Respawn
        if self.player.rect.top > self.death_y:
            self._respawn()

        # Ziel erreicht? Kurze Anzeige, dann weiter
        if not self.clearing and self._reached_goal():
            self.clearing = True
            self.clear_timer = 0.9

        if self.clearing:
            self.clear_timer -= dt
            if self.clear_timer <= 0:
                self._advance_level()
                return

        self.particles.update(dt)
        self.camera.follow(self.player.rect, dt=dt)

    # ---------- Hintergrund ----------
    def _draw_background(self, screen: pygame.Surface):
        screen.blit(self.sky, (0, 0))
        for surf, factor in self.cloud_layers:
            x = int(-self.camera.x * factor) % surf.get_width()
            screen.blit(surf, (x - surf.get_width(), 0))
            screen.blit(surf, (x, 0))

    # ---------- Start-/Ziel-Markierungen ----------
    def _draw_start_marker(self, screen: pygame.Surface):
        x = int(self.spawn[0] - self.camera.x)
        y = int(self.spawn[1] - self.camera.y)
        pole = pygame.Rect(x - 6, y + 4, 3, 20)
        pygame.draw.rect(screen, (60, 50, 40), pole)
        pygame.draw.polygon(screen, (255, 230, 120), [(x - 3, y + 6), (x + 14, y + 12), (x - 3, y + 18)])

    def _draw_goals(self, screen: pygame.Surface):
        for g in self.goals:
            r = pygame.Rect(int(g.x - self.camera.x), int(g.y - self.camera.y), g.w, g.h)
            pygame.draw.rect(screen, (60, 50, 40), (r.centerx - 2, r.bottom - 24, 3, 24))
            pygame.draw.polygon(screen, (80, 210, 120),
                                [(r.centerx + 1, r.bottom - 24), (r.centerx + 18, r.bottom - 20), (r.centerx + 1, r.bottom - 16)])

    def draw(self, screen: pygame.Surface):
        self._draw_background(screen)

        # Inseln (nur Oberflächen zeichnen)
        draw_tiles_islands(screen, self.camera, self.tiles)

        # Start & Ziele
        self._draw_start_marker(screen)
        self._draw_goals(screen)

        # Player & Partikel
        self.player.draw(screen, self.camera)
        self.particles.draw(screen, self.camera)

        # HUD
        title = f"{self.level_name.replace('.csv','')}"
        if HAS_FREETYPE:
            self.font.render_to(screen, (12, 10), f"A/D laufen  |  SPACE springen   ·   {title}", (230, 230, 240))
            if self.clearing:
                self.font.render_to(screen, (WIDTH//2 - 80, 40), "Level geschafft!", (255, 255, 255))
        else:
            hud = self.font.render(f"A/D laufen  |  SPACE springen   ·   {title}", True, (230, 230, 240))
            screen.blit(hud, (12, 10))
