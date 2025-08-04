# entities/player.py
import math
import pygame
from settings import (
    GRAVITY, MAX_FALL, MOVE_ACCEL, MOVE_DECEL,
    MAX_SPEED, JUMP_VEL, JUMP_CUT, COYOTE_TIME, JUMP_BUFFER
)
from core.utils import clamp


class Player:
    def __init__(self, x, y):
        # Physik / Kollision
        self.rect = pygame.Rect(int(x), int(y), 16, 22)
        self.vx = 0.0
        self.vy = 0.0

        # Ground-Status & Sprung-Hilfen
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.jump_held = False
        self.jump_was_held = False

        # Visuelles/Anim
        self.facing = 1
        self.current = "idle"
        self.anim_t = 0.0  # für leichtes Wippen

    # -------- Input --------
    def handle_input(self):
        keys = pygame.key.get_pressed()
        left  = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        jump  = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]

        # Horizontal bewegen
        if left ^ right:
            self.vx += MOVE_ACCEL * (1 if right else -1)
            self.facing = 1 if right else -1
        else:
            self.vx *= MOVE_DECEL
        self.vx = clamp(self.vx, -MAX_SPEED, MAX_SPEED)

        # Jump-Buffer
        if jump:
            self.jump_buffer_timer = JUMP_BUFFER

        # Variabler Sprung (Jump-Cut)
        if not jump and self.jump_held and self.vy < 0:
            self.vy *= JUMP_CUT

        self.jump_was_held = self.jump_held
        self.jump_held = jump

    # -------- Update / Physik --------
    def update(self, dt, tiles):
        # Timer
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)
        self.jump_buffer_timer = max(0.0, self.jump_buffer_timer - dt)

        # Sprung auslösen?
        if self.jump_buffer_timer > 0 and (self.on_ground or self.coyote_timer > 0):
            self.vy = JUMP_VEL
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jump_buffer_timer = 0.0

        # Schwerkraft
        self.vy = min(MAX_FALL, self.vy + GRAVITY * dt)

        # Bewegung + Kollision
        self._move_x(dt, tiles)
        self._move_y(dt, tiles)

        # Simple State (für spätere Animationen)
        if not self.on_ground:
            self.current = "jump"
        else:
            self.current = "run" if abs(self.vx) > 30 else "idle"

        # Wipp-Animation (schneller bei Bewegung)
        self.anim_t += dt * (6 + min(6, abs(self.vx) / 40))

    def _move_x(self, dt, tiles):
        self.rect.x += int(self.vx * dt)
        for t in tiles:
            if self.rect.colliderect(t):
                if self.vx > 0:
                    self.rect.right = t.left
                elif self.vx < 0:
                    self.rect.left = t.right
                self.vx = 0

    def _move_y(self, dt, tiles):
        self.rect.y += int(self.vy * dt)
        self.on_ground = False
        for t in tiles:
            if self.rect.colliderect(t):
                if self.vy > 0:  # Boden berührt
                    self.rect.bottom = t.top
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:  # Kopf stößt an
                    self.rect.top = t.bottom
                    self.vy = 0

    # -------- Zeichnen --------
    def draw(self, screen, camera):
        # kleine Wipp-Animation
        bob = int(math.sin(self.anim_t) * (2 if self.on_ground else 1))

        # Bildschirm-Rect
        r = camera.world_to_screen(self.rect)
        x, y, w, h = r.x, r.y + bob, r.w, r.h

        # Outline (dunkel)
        outline = pygame.Rect(x - 2, y - 2, w + 4, h + 4)
        pygame.draw.rect(screen, (30, 30, 40), outline, border_radius=10)

        # Körper (hell)
        body = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (240, 245, 255), body, border_radius=10)

        # Kopf-Kontur (oben leicht oval)
        head_r = pygame.Rect(x - 2, y - 10, w + 4, h // 2 + 6)
        pygame.draw.ellipse(screen, (30, 30, 40), head_r, 2)

        # Augen (blicken leicht in Bewegungsrichtung)
        eye_y = y + h // 4
        eye_dx = 3 if self.vx >= 0 else -3
        pygame.draw.circle(screen, (30, 30, 40), (x + w // 3 + eye_dx, eye_y), 2)
        pygame.draw.circle(screen, (30, 30, 40), (x + 2 * w // 3 + eye_dx, eye_y), 2)

        # kleiner Schal/Akzent in Laufrichtung
        if self.vx > 20:
            pygame.draw.line(screen, (200, 60, 80), (x + w, y + h // 3), (x + w + 8, y + h // 3 - 3), 3)
        elif self.vx < -20:
            pygame.draw.line(screen, (200, 60, 80), (x, y + h // 3), (x - 8, y + h // 3 - 3), 3)
