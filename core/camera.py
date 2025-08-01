import pygame, random, math

class Camera:
    def __init__(self, width, height):
        self.x = 0.0
        self.y = 0.0
        self.w = width
        self.h = height
        self.deadzone = pygame.Rect(width*0.35, height*0.35, width*0.3, height*0.3)
        self.shake_t = 0.0
        self.shake_amp = 0.0

    def world_to_screen(self, rect: pygame.Rect) -> pygame.Rect:
        return pygame.Rect(int(rect.x - self.x), int(rect.y - self.y), rect.w, rect.h)

    def add_shake(self, amp: float = 6.0, time: float = 0.12):
        self.shake_amp = max(self.shake_amp, amp)
        self.shake_t = max(self.shake_t, time)

    def follow(self, target_rect: pygame.Rect, dt: float, lerp: float = 0.12):
        dz = pygame.Rect(self.x + self.deadzone.x, self.y + self.deadzone.y,
                         self.deadzone.w, self.deadzone.h)

        tx, ty = self.x, self.y
        if target_rect.centerx < dz.left:
            tx = target_rect.centerx - self.deadzone.left
        elif target_rect.centerx > dz.right:
            tx = target_rect.centerx - self.deadzone.right
        if target_rect.centery < dz.top:
            ty = target_rect.centery - self.deadzone.top
        elif target_rect.centery > dz.bottom:
            ty = target_rect.centery - self.deadzone.bottom

        # sanft folgen
        self.x += (tx - self.x) * lerp
        self.y += (ty - self.y) * lerp

        # Shake mit dt abbauen
        if self.shake_t > 0:
            self.shake_t -= dt
            self.x += random.uniform(-self.shake_amp, self.shake_amp)
            self.y += random.uniform(-self.shake_amp, self.shake_amp)
            if self.shake_t <= 0:
                self.shake_t = 0.0
                self.shake_amp = 0.0

        # **Pixel-snapping** verhindert Flimmern
        self.x = float(int(self.x))
        self.y = float(int(self.y))
