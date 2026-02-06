import sys
import random
import pygame

# =====================
# Settings
# =====================
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

BUG_RADIUS = 28
BUG_COLOR = (220, 60, 60)
FEATURE_SIZE = (180, 60)
FEATURE_COLOR = (50, 200, 130)
BACKGROUND = (25, 25, 35)

TITLE = "my_hunter - it's not a bug, it's a feature"

# =====================
# Helpers
# =====================

def create_bug():
    x = random.randint(BUG_RADIUS, WINDOW_WIDTH - BUG_RADIUS)
    y = random.randint(BUG_RADIUS, WINDOW_HEIGHT - BUG_RADIUS)
    vx = random.choice([-1, 1]) * random.uniform(160, 260)
    vy = random.choice([-1, 1]) * random.uniform(120, 220)
    return pygame.Vector2(x, y), pygame.Vector2(vx, vy)


def point_in_circle(point, center, radius):
    return (point - center).length_squared() <= radius * radius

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

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self, dt):
        pass

    def render(self):
        self.screen.fill(BACKGROUND)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)
