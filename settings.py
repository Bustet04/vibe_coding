from pathlib import Path

# Fenster
WIDTH, HEIGHT = 960, 540
FPS = 60

# Physik / Feel
GRAVITY = 1800.0         # Pixel/s^2
MAX_FALL = 1200.0        # Pixel/s
MOVE_ACCEL = 850.0       # Pixel/s^2
MOVE_DECEL = 0.82        # Dämpfung (0..1)
MAX_SPEED = 280.0        # Pixel/s
JUMP_VEL = -520.0        # Pixel/s
JUMP_CUT = 0.45          # Sprung kürzen beim Loslassen
COYOTE_TIME = 0.12       # s
JUMP_BUFFER = 0.12       # s

# Tiles
TILE_SIZE = 24

# Farben
BG = (26, 28, 38)
TILE_COLOR = (60, 160, 180)
PLAYER_COLOR = (240, 230, 100)

# Pfade
BASE_DIR = Path(__file__).parent
ASSETS = BASE_DIR / "assets"
LEVELS = ASSETS / "levels"
IMAGES = ASSETS / "images"
SOUNDS = ASSETS / "sounds"

