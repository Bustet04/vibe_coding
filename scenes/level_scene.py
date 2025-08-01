# scenes/level_scene.py
import pygame

# Optional schönerer Text
try:
    import pygame.freetype as freetype
    HAS_FREETYPE = True
except Exception:
    HAS_FREETYPE = False

from settings import WIDTH, HEIGHT, BG, LEVELS, IMAGES
from core.scene import Scene
from core.camera import Camera
from entities.player import Player

# CSV-Loader IMMER verfügbar machen
from entities.tiles import load_level_csv, build_tiles, draw_tiles

# TMX (Tiled) – optional; Fallback auf CSV falls nicht vorhanden
try:
    from entities.tiles_tmx import TMXLevel
    HAS_TMX = True
except Exception:
    HAS_TMX = False
    from entities.tiles import load_level_csv, build_tiles, draw_tiles

# Partikel optional
try:
    from systems.particles import ParticleSystem
    HAS_PARTICLES = True
except Exception:
    HAS_PARTICLES = False
    class ParticleSystem:
        def __init__(self): pass
        def emit_dust(self, *a, **k): pass
        def update(self, dt): pass
        def draw(self, screen, camera): pass


class LevelScene(Scene):
    def enter(self):
        # Parallax-Hintergründe (Bilder wenn vorhanden, sonst Farbflächen)
        self.bg_layers: list[tuple[pygame.Surface, float]] = []
        for i, factor in enumerate([0.2, 0.4, 0.7]):
            path = IMAGES / f"parallax_{i+1}.png"
            if path.exists():
                surf = pygame.image.load(str(path)).convert()
            else:
                surf = pygame.Surface((WIDTH * 2, HEIGHT))
                surf.fill((20 + 12 * i, 24 + 10 * i, 36 + 8 * i))
            self.bg_layers.append((surf, factor))

        # Level laden (TMX bevorzugt, CSV als Fallback)
        self.using_tmx = False
        if HAS_TMX and (LEVELS / "level1.tmx").exists():
            self.level = TMXLevel(LEVELS / "level1.tmx")
            self.tiles = self.level.collision_rects
            spawn = self.level.player_spawn
            self.using_tmx = True
        else:
            grid = load_level_csv(LEVELS / "level1.csv")
            self.tiles, spawn = build_tiles(grid)

        # Player, Kamera, Partikel
        self.player = Player(*spawn)
        self.camera = Camera(WIDTH, HEIGHT)
        self.particles = ParticleSystem()

        # HUD-Font
        if HAS_FREETYPE:
            self.font = freetype.SysFont("Segoe UI", 18)
        else:
            self.font = pygame.font.SysFont(None, 20)

        # Vignette (dezente Abdunklung zum Rand)
        self.vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(0, min(WIDTH, HEIGHT) // 2, 2):
            alpha = int(160 * (i / (min(WIDTH, HEIGHT) / 2)))
            pygame.draw.rect(self.vignette, (0, 0, 0, alpha), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), 1)

    def handle_event(self, e):
        # Aktuell alles über get_pressed()
        pass

    def update(self, dt: float):
        # Landungserkennung für Partikel/Shake
        prev_ground = self.player.on_ground

        self.player.handle_input()
        self.player.update(dt, self.tiles)

        if not prev_ground and self.player.on_ground:
            # Staub & leichter Screen-Shake bei Landung
            self.particles.emit_dust(self.player.rect.centerx, self.player.rect.bottom, n=8)
            self.camera.add_shake(amp=4, time=0.08)

        self.particles.update(dt)
        self.camera.follow(self.player.rect)

    def _draw_parallax(self, screen: pygame.Surface):
        for surf, factor in self.bg_layers:
            # Kachelt die Parallax-Fläche horizontal
            x = int(-self.camera.x * factor) % surf.get_width()
            screen.blit(surf, (x - surf.get_width(), 0))
            screen.blit(surf, (x, 0))

    def draw(self, screen: pygame.Surface):
        screen.fill(BG)
        self._draw_parallax(screen)

        # Tile-Rendering
        if self.using_tmx:
            # sichtbare Layer „ground“, „decor“ zeichnen, falls vorhanden
            for name in ("ground", "decor"):
                if name in self.level.tmx.layernames:
                    self.level.draw_layer(screen, self.camera, name)
        else:
            # CSV-Fallback
            draw_tiles(screen, self.camera, self.tiles)

        # Player & Partikel
        self.player.draw(screen, self.camera)
        self.particles.draw(screen, self.camera)

        # HUD
        if HAS_FREETYPE:
            self.font.render_to(screen, (12, 10), "A/D laufen  |  SPACE springen", (230, 230, 240))
        else:
            hud = self.font.render("A/D laufen  |  SPACE springen", True, (230, 230, 240))
            screen.blit(hud, (12, 10))

        # Vignette
        screen.blit(self.vignette, (0, 0))
