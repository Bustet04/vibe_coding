# entities/anim.py
import pygame
class Animation:
    def __init__(self, sheet: pygame.Surface, frame_w, frame_h, frames: list[int], fps=10, loop=True):
        self.frames = []
        sheet = sheet.convert_alpha()
        cols = sheet.get_width() // frame_w
        for idx in frames:
            x = (idx % cols) * frame_w
            y = (idx // cols) * frame_h
            self.frames.append(sheet.subsurface(pygame.Rect(x, y, frame_w, frame_h)))
        self.fps = fps; self.loop = loop
        self.t = 0.0; self.i = 0

    def reset(self): self.t = 0.0; self.i = 0
    def update(self, dt):
        self.t += dt
        step = 1.0 / self.fps
        while self.t >= step:
            self.t -= step
            self.i += 1
            if self.i >= len(self.frames):
                self.i = 0 if self.loop else len(self.frames)-1
    def frame(self): return self.frames[self.i]
