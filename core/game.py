import pygame
from .scene import Scene

class Game:
    def __init__(self, width, height, title="Jump'n'Run"):
        pygame.init()
        flags = pygame.SCALED | pygame.DOUBLEBUF   # <— neu
        self.screen = pygame.display.set_mode((width, height), flags)
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.scenes: list[Scene] = []
        self.running = True

    def push(self, scene: Scene):
        self.scenes.append(scene)
        scene.enter()

    def pop(self):
        scene = self.scenes.pop()
        scene.exit()

    def replace(self, scene: Scene):
        if self.scenes:
            self.pop()
        self.push(scene)

    def run(self, fps=60):
        while self.running and self.scenes:
            dt_ms = self.clock.tick(fps)
            dt = dt_ms / 1000.0

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scenes[-1].handle_event(e)

            self.scenes[-1].update(dt)
            self.scenes[-1].draw(self.screen)
            pygame.display.flip()

        pygame.quit()
