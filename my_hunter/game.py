import sys
import random
import math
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

# Flowey spritesheet
FLOWEY_FRAME_WIDTH = 21
FLOWEY_FRAME_HEIGHT = 22
FLOWEY_FRAMES_COUNT = 8
FLOWEY_FRAME_SPACING = 1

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
        self.music_started = False
        
        # UI Elements
        self.play_button = pygame.Rect(0, 0, 200, 60)
        self.play_button_base = self.play_button.copy()
        self.play_button.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        self.play_button_base.center = self.play_button.center
        self.font = pygame.font.Font(None, 48)
        self.button_exploded = False
        self.particles = []
        self.screen_shake_offset = (0, 0)
        
        # Load background
        self.bg = pygame.image.load("assets/images/arakis_epitech.png")
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Load music (but don't play yet)
        pygame.mixer.music.load("assets/musics/Spear_of_Justice.mp3")
        pygame.mixer.music.set_volume(0.5)
        
        # Load Flowey spritesheet
        self.flowey_sheet = pygame.image.load("assets/images/flower_undertale.png")
        self.flowey_frames = []
        for i in range(FLOWEY_FRAMES_COUNT):
            x = 1 + i * (FLOWEY_FRAME_WIDTH + FLOWEY_FRAME_SPACING)
            y = 397
            frame = self.flowey_sheet.subsurface(pygame.Rect(x, y, FLOWEY_FRAME_WIDTH, FLOWEY_FRAME_HEIGHT))
            frame = frame.copy()
            # Set color key for transparency (purple background)
            frame.set_colorkey((195, 134, 255))
            # Scale up 5x
            frame = pygame.transform.scale(frame, (FLOWEY_FRAME_WIDTH * 5, FLOWEY_FRAME_HEIGHT * 5))
            self.flowey_frames.append(frame)
        
        self.flowey_frame_index = 0
        self.flowey_frame_timer = 0
        self.flowey_frame_duration = 0.1
        self.flowey_visible = False
        self.flowey_pos = (WINDOW_WIDTH // 2 - (FLOWEY_FRAME_WIDTH * 5) // 2 + 14, 
                          WINDOW_HEIGHT // 2 - (FLOWEY_FRAME_HEIGHT * 5) // 2 - 10)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self, dt):
        self.elapsed_time += dt
        
        # Start music after 5 seconds
        if self.elapsed_time >= 5.0 and not self.music_started:
            pygame.mixer.music.play(-1)
            self.music_started = True
        
        # Tremblement du bouton et de la fenetre 11s apres la musique (a 16s total) pendant 3s
        if self.music_started and self.elapsed_time >= 16.0 and self.elapsed_time < 19.0:
            time_since_start = self.elapsed_time - 16.0
            # Amplitude augmente progressivement de 0 a 20 pixels
            amplitude = (time_since_start / 3.0) * 20
            offset_x = random.randint(-int(amplitude), int(amplitude))
            offset_y = random.randint(-int(amplitude), int(amplitude))
            self.play_button.x = self.play_button_base.x + offset_x
            self.play_button.y = self.play_button_base.y + offset_y
            self.screen_shake_offset = (offset_x, offset_y)
        # Explosion apres 19s
        elif self.music_started and self.elapsed_time >= 19.0 and not self.button_exploded:
            self.button_exploded = True
            self.flowey_visible = True
            # Creer des particules
            for _ in range(15):
                angle = random.uniform(0, 6.28)
                speed = random.uniform(200, 400)
                vx = speed * math.cos(angle)
                vy = speed * math.sin(angle)
                self.particles.append({
                    'x': self.play_button_base.centerx,
                    'y': self.play_button_base.centery,
                    'vx': vx,
                    'vy': vy,
                    'lifetime': 1.5
                })
        else:
            self.screen_shake_offset = (0, 0)
        
        # Mettre a jour les particules
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['lifetime'] -= dt
            if p['lifetime'] <= 0:
                self.particles.remove(p)
        
        # Animate Flowey
        if self.flowey_visible:
            self.flowey_frame_timer += dt
            if self.flowey_frame_timer >= self.flowey_frame_duration:
                self.flowey_frame_timer = 0
                self.flowey_frame_index = (self.flowey_frame_index + 1) % FLOWEY_FRAMES_COUNT

    def render(self):
        shake_x, shake_y = self.screen_shake_offset
        self.screen.blit(self.bg, (shake_x, shake_y))
        
        # Rendre le bouton si non explose
        if not self.button_exploded:
            pygame.draw.rect(self.screen, FEATURE_COLOR, self.play_button, border_radius=8)
            text = self.font.render("PLAY", True, (255, 255, 255))
            text_rect = text.get_rect(center=self.play_button.center)
            self.screen.blit(text, text_rect)
        
        # Rendre Flowey apres explosion
        if self.flowey_visible:
            self.screen.blit(self.flowey_frames[self.flowey_frame_index], self.flowey_pos)
        
        # Rendre les particules
        for p in self.particles:
            pygame.draw.circle(self.screen, FEATURE_COLOR, (int(p['x']), int(p['y'])), 5)
        
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)
