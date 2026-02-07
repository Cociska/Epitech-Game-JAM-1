"""
Game Configuration Constants
All tunable parameters for my_hunter
"""

# =====================
# WINDOW & DISPLAY
# =====================

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60
TITLE = "my_hunter - it's not a bug, it's a feature"

# =====================
# COLORS
# =====================

FEATURE_COLOR = (50, 200, 130)  # Green accent
SPRITE_COLORKEY = (195, 134, 255)  # Purple to remove from sprites
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# =====================
# FLOWEY CHARACTER
# =====================

FLOWEY_FRAME_WIDTH = 21
FLOWEY_FRAME_HEIGHT = 22
FLOWEY_FRAMES_COUNT = 8
FLOWEY_FRAME_SPACING = 1
FLOWEY_SCALE = 5
FLOWEY_FRAME_DURATION = 0.1

# =====================
# BUTTON & UI
# =====================

PLAY_BUTTON_WIDTH = 200
PLAY_BUTTON_HEIGHT = 60
FONT_BUTTON_SIZE = 48
FONT_SCORE_SIZE = 72

# =====================
# TIMING EVENTS (SECONDS)
# =====================

MUSIC_DELAY = 5.0           # Music starts
TREMBLE_START = 16.0        # Button shaking begins
TREMBLE_DURATION = 3.0      # How long shaking lasts
EXPLOSION_START = 19.0      # Button explodes

# =====================
# MOUSE ANIMATION
# =====================

MOUSE_FRAME_DURATION = 0.15  # Time between animation frames
PHASE_DURATIONS = [1.8, 1.6, 1.2, 1.6]  # [Phase1, Phase2, Phase3, Phase4] - faster in R2

# Mouse movement phases
PHASE1_ARC = 37             # Y offset during tilted entry
PHASE1_X_END = 310          # End X for phase 1
PHASE2_X_RANGE = (305, 534) # X range for phase 2
PHASE3_X_RANGE = (534, 731) # X range for phase 3
PHASE3_ARC_HEIGHT = 100     # Jump height
PHASE4_X_END = 1056         # End X for phase 4
PHASE4_Y_OFFSET = 4         # Y offset during phase 4

# =====================
# MOUSE SPAWNING
# =====================

MICE_START = 19.5                           # When spawning begins
MICE_PER_20SEC = 13                         # Total mice to spawn
MICE_SPAWN_INTERVAL = 20.0 / MICE_PER_20SEC # ~1.54s between spawns
MICE_SPAWN_RANDOMNESS = (0.6, 1.4)          # ±40% variation for chaos

# =====================
# EXPLOSION & PARTICLES
# =====================

EXPLOSION_PARTICLES = 15
PARTICLE_SPEED_RANGE = (200, 400)
PARTICLE_LIFETIME = 1.5
PARTICLE_SIZE = 5

# =====================
# TREMBLING EFFECT
# =====================

TREMBLE_MAX_AMPLITUDE = 20  # Pixels

# =====================
# GAME ENDING
# =====================

DARKENING_DURATION = 3.0    # Time to fade to black
LAUGH_VOLUME = 1.0          # 100%

# =====================
# ROUND SYSTEM
# =====================

ROUND1_MICE_COUNT = 13
ROUND2_MICE_COUNT = 55  # 4.2x more mice
ROUND2_SPEED_MULTIPLIER = 1.8  # 80% faster
ROUND2_SPEED_VARIATION = (1.4, 2.2)  # Highly variable speeds

# Round 1 completion sequence
GAME_OVER_DELAY = 3.0  # Wait before showing game over
GAME_OVER_DISPLAY = 5.0  # How long to show game over screen
SANS_TALK_DELAY = 4.0  # Delay after sans sound finishes to remove game over

# =====================
# AUDIO VOLUMES
# =====================

MUSIC_VOLUME = 0.5
SQUEAK_VOLUME = 0.25
DAMAGE_VOLUME = 0.4
HITFLOWEY_VOLUME = 0.5

# =====================
# AUDIO PATHS
# =====================

MUSIC_PATH = "assets/musics/Spear_of_Justice.mp3"
MUSIC_ROUND2_PATH = "assets/musics/undertale-megalovania.mp3"
SOUND_SQUEAK_PATH = "assets/sounds/sqek.mp3"
SOUND_DAMAGE_PATH = "assets/sounds/undertale-damage-taken.mp3"
SOUND_FLOWEY_HIT_PATH = "assets/sounds/floweyhitsound.mp3"
SOUND_FLOWEY_LAUGH_PATH = "assets/sounds/laught.mp3"
SOUND_SANS_TALKING_PATH = "assets/sounds/just-sans-talking.mp3"

# =====================
# SPRITE PATHS
# =====================

SPRITE_BACKGROUND_PATH = "assets/images/arakis_epitech.png"
SPRITE_MOUSE_SHEET_PATH = "assets/images/mouse_sprite.png"
SPRITE_FLOWEY_PATH = "assets/images/flower_undertale.png"
SPRITE_GAMEOVER_PATH = "assets/images/game_over.png"
SPRITE_HEARTS_PATH = "assets/images/flower_undertale.png"  # Same file as Flowey

# =====================
# SPRITE COORDINATES (x1, y1, x2, y2)
# =====================

# Mouse phase 1: Tilted entry (3 frames)
MOUSE_PHASE1_COORDS = [
    (98, 1582, 193, 1782),
    (98, 1092, 193, 1305),
    (98, 598, 193, 787)
]

# Mouse phases 2-4: Upright run (3 frames)
MOUSE_PHASE2_COORDS = [
    (118, 1822, 348, 1916),
    (118, 1327, 345, 1417),
    (149, 816, 349, 917)
]
