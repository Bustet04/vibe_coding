from pathlib import Path

# Fenster
WIDTH, HEIGHT = 960, 540
FPS = 60

# Physik / Feel (Pixel & Sekunden)
GRAVITY     = 1800.0
MAX_FALL    = 1200.0
MOVE_ACCEL  = 850.0
MOVE_DECEL  = 0.82
MAX_SPEED   = 280.0
JUMP_VEL    = -520.0
JUMP_CUT    = 0.45    # <— WICHTIG: Sprung kürzen beim Loslassen
COYOTE_TIME = 0.12
JUMP_BUFFER = 0.12



# Tiles
TILE_SIZE = 24

# Farben (Sky-Level)
BG_TOP        = (120, 190, 255)     # Himmel oben
BG_BOTTOM     = (20, 30, 60)        # Himmel unten (Tiefe)
ISLAND_GRASS  = (70, 200, 120)
ISLAND_DIRT   = (90, 70, 50)
ISLAND_SHADOW = (0, 0, 0, 90)       # Alpha-Schatten
CLOUD_COLOR   = (255, 255, 255, 160)

# Platzhalterfarben (Kompatibilität / Fallbacks)
PLAYER_COLOR  = (255, 245, 160)     # Player-Rechteck bis Sprites kommen
TILE_COLOR    = (60, 160, 180)      # nur falls alte Draw-Funktion genutzt wird
BG            = (26, 28, 38)        # Fallback-Hintergrund (wird meist nicht mehr genutzt)

# Pfade
BASE_DIR = Path(__file__).parent
ASSETS   = BASE_DIR / "assets"
LEVELS   = ASSETS / "levels"
IMAGES   = ASSETS / "images"
SOUNDS   = ASSETS / "sounds"
