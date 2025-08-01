import pygame
from pygame import Rect
pygame.init()

# --- Einstellungen ---
W, H = 960, 540
SCALE = 2
FPS = 60

# Physik/Feel
GRAVITY = 0.5
MAX_FALL = 14
MOVE_ACCEL = 0.7
MOVE_DECEL = 0.8
MAX_SPEED = 4.2
JUMP_VEL = -10.5
JUMP_CUT = 0.55         # wie stark der Sprung beim Loslassen gekürzt wird
COYOTE_FRAMES = 8       # Sprung noch kurz nach Verlassen der Kante
JUMP_BUFFER_FRAMES = 8  # Tastendruck kurz vorm Landen puffern

# Farben
BG = (28, 28, 40)
TILE = (60, 160, 180)
PLAYER = (240, 230, 100)

screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
pygame.display.set_caption("Jump'n'Run – MVP")

# --- Level (einfache Tilemap) ---
LEVEL = [
    "....................................................",
    "....................................................",
    "....................................................",
    "......................####..........................",
    "....................................................",
    "..............####..................................",
    "....................................................",
    ".....####...........................................",
    "....................................................",
    "############################....####################",
]
TILE_SIZE = 24

tiles = []
for y, row in enumerate(LEVEL):
    for x, ch in enumerate(row):
        if ch == "#":
            tiles.append(Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))

# --- Kamera ---
camera_x = 0
camera_y = 0

def world_to_screen(r: Rect) -> Rect:
    return Rect(r.x - camera_x, r.y - camera_y, r.w, r.h)

# --- Spieler ---
class Player:
    def __init__(self, x, y):
        self.rect = Rect(x, y, 16, 22)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.coyote = 0
        self.jump_buffer = 0
        self.jump_held = False

    def input(self):
        keys = pygame.key.get_pressed()
        left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        jump = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]

        # Horizontal
        if left ^ right:
            self.vx += MOVE_ACCEL * (1 if right else -1)
        else:
            # Abbremsen
            self.vx *= MOVE_DECEL

        self.vx = max(-MAX_SPEED, min(MAX_SPEED, self.vx))

        # Jump-Buffer aktualisieren
        if jump:
            self.jump_buffer = JUMP_BUFFER_FRAMES
        else:
            self.jump_buffer = max(0, self.jump_buffer - 1)

        # Variable Sprunghöhe
        if not jump and self.jump_held:
            if self.vy < 0:  # steigt noch
                self.vy *= JUMP_CUT
        self.jump_held = jump

    def physics(self):
        # Schwerkraft
        self.vy = min(MAX_FALL, self.vy + GRAVITY)

        # Coyote runterzählen
        if self.on_ground:
            self.coyote = COYOTE_FRAMES
        else:
            self.coyote = max(0, self.coyote - 1)

        # Sprung ausführen, wenn möglich
        if (self.jump_buffer > 0) and (self.on_ground or self.coyote > 0):
            self.vy = JUMP_VEL
            self.on_ground = False
            self.coyote = 0
            self.jump_buffer = 0

        # X-Bewegung + Kollision
        self.rect.x += int(round(self.vx))
        self._collide(axis="x")

        # Y-Bewegung + Kollision
        self.rect.y += int(round(self.vy))
        self.on_ground = False
        self._collide(axis="y")

    def _collide(self, axis: str):
        global tiles
        for t in tiles:
            if self.rect.colliderect(t):
                if axis == "x":
                    if self.vx > 0:
                        self.rect.right = t.left
                    elif self.vx < 0:
                        self.rect.left = t.right
                    self.vx = 0
                else:
                    if self.vy > 0:
                        self.rect.bottom = t.top
                        self.vy = 0
                        self.on_ground = True
                    elif self.vy < 0:
                        self.rect.top = t.bottom
                        self.vy = 0

    def update(self):
        self.input()
        self.physics()

    def draw(self, surf):
        pygame.draw.rect(surf, PLAYER, world_to_screen(self.rect))

player = Player(80, 0)

# --- Hauptloop ---
running = True
while running:
    dt = clock.tick(FPS)  # für spätere zeitbasierte Effekte
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

    # Update
    player.update()

    # Kamera folgt (sanft)
    target_cx = player.rect.centerx - W // 2
    target_cy = player.rect.centery - H // 2
    camera_x += (target_cx - camera_x) * 0.1
    camera_y += (target_cy - camera_y) * 0.1

    # Render
    screen.fill(BG)

    # Tiles
    for t in tiles:
        pygame.draw.rect(screen, TILE, world_to_screen(t))

    # Player
    player.draw(screen)

    # HUD simple
    font = pygame.font.SysFont(None, 20)
    txt = font.render("A/D=Links/Rechts, SPACE=Sprung  |  Coyote/Buffer aktiv", True, (200, 200, 220))
    screen.blit(txt, (12, 10))

    pygame.display.flip()

pygame.quit()
