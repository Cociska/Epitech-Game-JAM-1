import sys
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
        
        # UI Elements
        self.play_button = pygame.Rect(0, 0, 200, 60)
        self.play_button.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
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
        pass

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
