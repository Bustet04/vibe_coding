import pygame
import pygame
from settings import PLAYER_COLOR, GRAVITY, MAX_FALL, MOVE_ACCEL, MOVE_DECEL, MAX_SPEED, JUMP_VEL, JUMP_CUT, COYOTE_TIME, JUMP_BUFFER, IMAGES
from core.utils import clamp
from entities.anim import Animation
from settings import (PLAYER_COLOR, GRAVITY, MAX_FALL, MOVE_ACCEL, MOVE_DECEL,
                      MAX_SPEED, JUMP_VEL, JUMP_CUT, COYOTE_TIME, JUMP_BUFFER)
from core.utils import clamp

from settings import (
    PLAYER_COLOR, GRAVITY, MAX_FALL, MOVE_ACCEL, MOVE_DECEL,
    MAX_SPEED, JUMP_VEL, JUMP_CUT, COYOTE_TIME, JUMP_BUFFER
)
from core.utils import clamp


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(int(x), int(y), 16, 22)
        self.vx = 0.0
        self.vy = 0.0

        # WICHTIG: für LevelScene
        self.on_ground = False            # <— hinzufügen
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.jump_held = False
        self.jump_was_held = False

    def handle_input(self):
        keys = pygame.key.get_pressed()
        left  = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        jump  = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]

        # Horizontal
        if left ^ right:
            self.vx += MOVE_ACCEL * (1 if right else -1)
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

    def update(self, dt, tiles):
        # Coyote / Buffer
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)
        self.jump_buffer_timer = max(0.0, self.jump_buffer_timer - dt)

        # Sprung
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

    def _move_x(self, dt, tiles):
        self.rect.x += int(self.vx * dt)
        for t in tiles:
            if self.rect.colliderect(t):
                if self.vx > 0:   self.rect.right = t.left
                elif self.vx < 0: self.rect.left  = t.right
                self.vx = 0

    def _move_y(self, dt, tiles):
        self.rect.y += int(self.vy * dt)
        self.on_ground = False                        # <— vor der Kollision zurücksetzen
        for t in tiles:
            if self.rect.colliderect(t):
                if self.vy > 0:                      # Landen
                    self.rect.bottom = t.top
                    self.vy = 0
                    self.on_ground = True            # <— beim Landen setzen
                elif self.vy < 0:                    # Kopfstoß
                    self.rect.top = t.bottom
                    self.vy = 0

    def draw(self, screen, camera):
        pygame.draw.rect(screen, PLAYER_COLOR, camera.world_to_screen(self.rect))