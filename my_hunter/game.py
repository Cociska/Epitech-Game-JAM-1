import sys
import random
import pygame

# =====================
# Settings
# =====================
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

FEATURE_SIZE = (180, 60)
FEATURE_COLOR = (50, 200, 130)

TITLE = "my_hunter - it's not a bug, it's a feature"

# =====================
# Game
# =====================

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.score = 0
        self.running = True
        
        # Timer
        self.elapsed_time = 0
        
        # UI Elements
        self.play_button = pygame.Rect(0, 0, 200, 60)
        self.play_button_base = self.play_button.copy()
        self.play_button.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        self.play_button_base.center = self.play_button.center
        self.font = pygame.font.Font(None, 48)
        
        # Load background
        self.bg = pygame.image.load("assets/images/arakis_epitech.png")
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Load and play music
        pygame.mixer.music.load("assets/musics/Spear_of_Justice.mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self, dt):
        self.elapsed_time += dt
        
        # Tremblement du bouton après 11s pendant 3s
        if self.elapsed_time >= 11.0:
            time_since_start = self.elapsed_time - 11.0
            if time_since_start < 3.0:
                # Amplitude augmente progressivement de 0 à 15 pixels
                amplitude = (time_since_start / 3.0) * 15
                offset_x = random.randint(-int(amplitude), int(amplitude))
                offset_y = random.randint(-int(amplitude), int(amplitude))
                self.play_button.x = self.play_button_base.x + offset_x
                self.play_button.y = self.play_button_base.y + offset_y
            else:
                self.play_button.x = self.play_button_base.x
                self.play_button.y = self.play_button_base.y

    def render(self):
        self.screen.blit(self.bg, (0, 0))
        pygame.draw.rect(self.screen, FEATURE_COLOR, self.play_button, border_radius=8)
        text = self.font.render("PLAY", True, (255, 255, 255))
        text_rect = text.get_rect(center=self.play_button.center)
        self.screen.blit(text, text_rect)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)
