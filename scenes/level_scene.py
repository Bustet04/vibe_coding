import pygame
try:
    import pygame.freetype as freetype
    HAS_FREETYPE = True
except Exception:
    HAS_FREETYPE = False

from settings import WIDTH, HEIGHT, BG, LEVELS, IMAGES
from core.scene import Scene
from core.camera import Camera
from entities.player import Player
from entities.tiles import load_level_csv, build_tiles, draw_tiles
try:
    from entities.tiles_tmx import TMXLevel
    HAS_TMX = True
except Exception:
    HAS_TMX = False
try:
    from systems.particles import ParticleSystem
except Exception:
    class ParticleSystem:
        def __init__(self): pass
        def emit_dust(self, *a, **k): pass
        def update(self, dt): pass
        def draw(self, screen, camera): pass

class LevelScene(Scene):
    def enter(self):
        self.bg_layers: list[tuple[pygame.Surface, float]] = []
        for i, factor in enumerate([0.2, 0.4, 0.7]):
            path = IMAGES / f"parallax_{i+1}.png"
            if path.exists():
                surf = pygame.image.load(str(path)).convert()
            else:
                surf = pygame.Surface((WIDTH*2, HEIGHT))
                surf.fill((20+12*i, 24+10*i, 36+8*i))
            self.bg_layers.append((surf, factor))

        self.using_tmx = False
        if HAS_TMX and (LEVELS / "level1.tmx").exists():
            self.level = TMXLevel(LEVELS / "level1.tmx")
            self.tiles = self.level.collision_rects
            spawn = self.level.player_spawn
            self.using_tmx = True
        else:
            grid = load_level_csv(LEVELS / "level1.csv")
            self.tiles, spawn = build_tiles(grid)

        self.player = Player(*spawn)
        self.camera = Camera(WIDTH, HEIGHT)
        self.particles = ParticleSystem()

        if HAS_FREETYPE:
            self.font = freetype.SysFont("Segoe UI", 18)
        else:
            self.font = pygame.font.SysFont(None, 20)

        self.use_vignette = False  # <— Vignette AUS, verhindert Linien/Flimmern
        if self.use_vignette:
            self.vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for i in range(0, min(WIDTH, HEIGHT)//2, 2):
                alpha = int(140 * (i / (min(WIDTH, HEIGHT)/2)))
                pygame.draw.rect(self.vignette, (0,0,0,alpha), (i,i,WIDTH-2*i,HEIGHT-2*i), 1)

    def handle_event(self, e):
        pass

    def update(self, dt: float):
        prev_ground = self.player.on_ground
        prev_vy = self.player.vy

        self.player.handle_input()
        self.player.update(dt, self.tiles)

        # Shake NUR bei echter Landung (aus der Luft, mit Impact)
        if (not prev_ground) and self.player.on_ground and prev_vy > 300:
            self.particles.emit_dust(self.player.rect.centerx, self.player.rect.bottom, n=8)
            # leichtes Shake
            self.camera.add_shake(amp=3, time=0.06)

        self.particles.update(dt)
        self.camera.follow(self.player.rect, dt=dt)

    def _draw_parallax(self, screen: pygame.Surface):
        for surf, factor in self.bg_layers:
            x = int((-self.camera.x * factor)) % surf.get_width()  # integer -> keine Nähte
            screen.blit(surf, (x - surf.get_width(), 0))
            screen.blit(surf, (x, 0))

    def draw(self, screen: pygame.Surface):
        screen.fill(BG)
        self._draw_parallax(screen)

        if self.using_tmx:
            for name in ("ground", "decor"):
                if name in self.level.tmx.layernames:
                    self.level.draw_layer(screen, self.camera, name)
        else:
            draw_tiles(screen, self.camera, self.tiles)

        self.player.draw(screen, self.camera)
        self.particles.draw(screen, self.camera)

        if HAS_FREETYPE:
            self.font.render_to(screen, (12, 10), "A/D laufen  |  SPACE springen", (230,230,240))
        else:
            hud = self.font.render("A/D laufen  |  SPACE springen", True, (230,230,240))
            screen.blit(hud, (12, 10))

        if getattr(self, "use_vignette", False):
            screen.blit(self.vignette, (0, 0))
