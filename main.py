from core.game import Game
from settings import WIDTH, HEIGHT, FPS
from scenes.level_scene import LevelScene

if __name__ == "__main__":
    game = Game(WIDTH, HEIGHT, "Jump'n'Run – Struktur")
    game.push(LevelScene(game))
    game.run(FPS)
