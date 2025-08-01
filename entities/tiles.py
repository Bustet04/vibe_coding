import csv
import pygame
from settings import TILE_SIZE, TILE_COLOR

def load_level_csv(path):
    grid = []
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.reader(f):
            grid.append(row)
    return grid

def build_tiles(grid):
    tiles = []
    player_spawn = (64, 0)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == '#':
                tiles.append(pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
            elif ch == 'P':
                player_spawn = (x*TILE_SIZE, y*TILE_SIZE - 8)
    return tiles, player_spawn

def draw_tiles(screen, camera, tiles):
    for t in tiles:
        pygame.draw.rect(screen, TILE_COLOR, camera.world_to_screen(t))
