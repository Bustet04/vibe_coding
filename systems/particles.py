# systems/particles.py
import pygame, random
class Particle:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vx = random.uniform(-40, 40)
        self.vy = random.uniform(-120, -60)
        self.life = 0.35
        self.size = random.randint(2, 4)
    def update(self, dt):
        self.vy += 600*dt
        self.x += self.vx*dt; self.y += self.vy*dt
        self.life -= dt
    def draw(self, screen, camera):
        if self.life > 0:
            a = max(0, min(255, int(255*self.life/0.35)))
            pygame.draw.rect(screen, (200,200,200,a), pygame.Rect(int(self.x - camera.x), int(self.y - camera.y), self.size, self.size))

class ParticleSystem:
    def __init__(self): self.ps=[]
    def emit_dust(self, x, y, n=8):
        for _ in range(n): self.ps.append(Particle(x, y))
    def update(self, dt): 
        for p in self.ps: p.update(dt)
        self.ps = [p for p in self.ps if p.life > 0]
    def draw(self, screen, camera):
        for p in self.ps: p.draw(screen, camera)
