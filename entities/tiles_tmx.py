# entities/tiles_tmx.py
import pygame
from pytmx.util_pygame import load_pygame
from settings import TILE_SIZE

class TMXLevel:
    def __init__(self, path):
        self.tmx = load_pygame(str(path))
        self.collision_rects: list[pygame.Rect] = []
        self.player_spawn = (64, 0)

        # Collision aus Object-Layer "collision" lesen (empfohlen)
        if "collision" in self.tmx.layernames:
            for obj in self.tmx.get_layer_by_name("collision"):
                r = pygame.Rect(int(obj.x), int(obj.y), int(obj.width), int(obj.height))
                self.collision_rects.append(r)

        # Alternativ: jede Kachel mit Property collide=true
        for layer in self.tmx.visible_layers:
            if hasattr(layer, "tiles"):
                for x, y, gid in layer.tiles():
                    tile = self.tmx.get_tile_properties_by_gid(gid)
                    if tile and tile.get("spawn") is True:
                        self.player_spawn = (x*TILE_SIZE, y*TILE_SIZE - 8)
                    if tile and tile.get("collide") is True:
                        r = pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        self.collision_rects.append(r)

    def draw_layer(self, screen, camera, name: str):
        layer = self.tmx.get_layer_by_name(name)
        for x, y, gid in layer.tiles():
            img = self.tmx.get_tile_image_by_gid(gid)
            if img:
                screen.blit(img, (x*TILE_SIZE - camera.x, y*TILE_SIZE - camera.y))
