import pygame
from pathlib import Path

def resource_path(*parts) -> str:
    return str(Path(*parts))

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def vertical_gradient(w, h, top_color, bottom_color):
    surf = pygame.Surface((w, h)).convert()
    r1,g1,b1 = top_color; r2,g2,b2 = bottom_color
    for y in range(h):
        t = y/(h-1)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        pygame.draw.line(surf, (r,g,b), (0,y), (w,y))
    return surf
