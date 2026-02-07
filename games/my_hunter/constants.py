from enum import Enum

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60
TITLE = "My_hunter - it's not a bug, it's a feature"

FEATURE_COLOR = (50, 200, 130)
SPRITE_COLORKEY = (195, 134, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

FLOWEY_FRAME_WIDTH = 21
FLOWEY_FRAME_HEIGHT = 22
FLOWEY_FRAMES_COUNT = 8
FLOWEY_FRAME_SPACING = 1
FLOWEY_SCALE = 5
FLOWEY_FRAME_DURATION = 0.1

PLAY_BUTTON_WIDTH = 200
PLAY_BUTTON_HEIGHT = 60
FONT_BUTTON_SIZE = 48
FONT_SCORE_SIZE = 72

MUSIC_DELAY = 5.0
TREMBLE_START = 16.0
TREMBLE_DURATION = 3.0
EXPLOSION_START = 19.0

MOUSE_FRAME_DURATION = 0.15
PHASE_DURATIONS = [1.8, 1.6, 1.2, 1.6]
PHASE1_ARC = 37
PHASE1_X_END = 310
PHASE2_X_RANGE = (305, 534)
PHASE3_X_RANGE = (534, 731)
PHASE3_ARC_HEIGHT = 100
PHASE4_X_END = 1056
PHASE4_Y_OFFSET = 4

MICE_START = 19.5
MICE_PER_20SEC = 13
MICE_SPAWN_INTERVAL = 20.0 / MICE_PER_20SEC
MICE_SPAWN_RANDOMNESS = (0.6, 1.4)

EXPLOSION_PARTICLES = 15
PARTICLE_SPEED_RANGE = (200, 400)
PARTICLE_LIFETIME = 1.5
PARTICLE_SIZE = 5

TREMBLE_MAX_AMPLITUDE = 20
DARKENING_DURATION = 3.0
LAUGH_VOLUME = 1.0

ROUND1_MICE_COUNT = 13
ROUND2_MICE_COUNT = 72
ROUND2_SPEED_MULTIPLIER = 3.6
ROUND2_SPEED_VARIATION = (2.8, 4.4)

GAME_OVER_DELAY = 3.0
GAME_OVER_DISPLAY = 5.0
GAME_OVER_EXIT_DELAY = 2.0
SANS_TALK_DELAY = 4.0

MUSIC_VOLUME = 0.5
SQUEAK_VOLUME = 0.25
DAMAGE_VOLUME = 0.4
HITFLOWEY_VOLUME = 0.5

MUSIC_PATH = "games/my_hunter/assets/musics/Spear_of_Justice.mp3"
MUSIC_ROUND2_PATH = "games/my_hunter/assets/musics/undertale-megalovania.mp3"
SOUND_SQUEAK_PATH = "games/my_hunter/assets/sounds/sqek.mp3"
SOUND_DAMAGE_PATH = "games/my_hunter/assets/sounds/undertale-damage-taken.mp3"
SOUND_FLOWEY_HIT_PATH = "games/my_hunter/assets/sounds/floweyhitsound.mp3"
SOUND_FLOWEY_LAUGH_PATH = "games/my_hunter/assets/sounds/laught.mp3"
SOUND_SANS_TALKING_PATH = "games/my_hunter/assets/sounds/just-sans-talking.mp3"

SPRITE_BACKGROUND_PATH = "games/my_hunter/assets/images/arakis_epitech.png"
SPRITE_MOUSE_SHEET_PATH = "games/my_hunter/assets/images/mouse_sprite.png"
SPRITE_FLOWEY_PATH = "games/my_hunter/assets/images/flower_undertale.png"
SPRITE_GAMEOVER_PATH = "games/my_hunter/assets/images/game_over.png"
SPRITE_HEARTS_PATH = "games/my_hunter/assets/images/flower_undertale.png"

MOUSE_PHASE1_COORDS = [(98, 1582, 193, 1782), (98, 1092, 193, 1305), (98, 598, 193, 787)]
MOUSE_PHASE2_COORDS = [(118, 1822, 348, 1916), (118, 1327, 345, 1417), (149, 816, 349, 917)]


class LoopKind(Enum):
    START = "start"  # stop 2s après l'apparition du game over
    END = "end"      # tout ce qui se passe après le game over
    FULL = "full"    # jeu complet actuel


DEFAULT_LOOP = LoopKind.FULL
