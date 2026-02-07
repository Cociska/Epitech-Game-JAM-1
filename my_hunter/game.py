import sys
import random
import math
import pygame

# =====================
# CONFIGURATION
# =====================

# Window settings
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60
TITLE = "my_hunter - it's not a bug, it's a feature"

# Colors and UI
FEATURE_COLOR = (50, 200, 130)

# Flowey sprite configuration
FLOWEY_FRAME_WIDTH = 21
FLOWEY_FRAME_HEIGHT = 22
FLOWEY_FRAMES_COUNT = 8
FLOWEY_FRAME_SPACING = 1

# Timing events
MUSIC_DELAY = 5.0          # When music starts
TREMBLE_START = 16.0       # When trembling begins
TREMBLE_DURATION = 3.0     # How long trembling lasts
EXPLOSION_START = 19.0     # When explosion happens

# Character animation phases
CHARACTER_START = 19.5     # When character animation starts
PHASE1_DURATION = 2.0      # Rotation run phase
PHASE2_DURATION = 2.0      # Ground run phase
PHASE3_DURATION = 1.5      # Jump phase
PHASE4_DURATION = 2.0      # Final run phase

# =====================
# GAME ENGINE
# =====================

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.score = 0
        self.running = True
        self.elapsed_time = 0
        self.music_started = False
        
        self._init_ui()
        self._load_assets()
        self._load_character_sprites()
        self._load_flowey_sprites()

    def _init_ui(self):
        """Initialize UI elements"""
        self.play_button = pygame.Rect(0, 0, 200, 60)
        self.play_button_base = self.play_button.copy()
        self.play_button.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        self.play_button_base.center = self.play_button.center
        self.font = pygame.font.Font(None, 48)
        self.button_exploded = False
        self.particles = []
        self.screen_shake_offset = (0, 0)

    def _load_assets(self):
        """Load background and music"""
        self.bg = pygame.image.load("assets/images/arakis_epitech.png")
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        pygame.mixer.music.load("assets/musics/Spear_of_Justice.mp3")
        pygame.mixer.music.set_volume(0.5)

    def _load_character_sprites(self):
        """Extract mouse sprites from sprite sheet and prepare for animation"""
        self.sprite_sheet = pygame.image.load("assets/images/mouse_sprite.png")
        
        # Phase 1: Running with rotation tilt (left side entry)
        phase1_coords = [
            (98, 1582, 193, 1782),
            (98, 1092, 193, 1305),
            (98, 598, 193, 787)
        ]
        self.phase1_sprites = self._extract_sprites(phase1_coords)
        
        # Phases 2-4: Running normally (upright)
        phase2_coords = [
            (118, 1822, 348, 1916),
            (118, 1327, 345, 1417),
            (149, 816, 349, 917)
        ]
        self.phase2_sprites = self._extract_sprites(phase2_coords)
        
        # Initialize animation state
        self.character_visible = False
        self.character_pos = (0, 340)
        self.character_phase = 0
        self.phase_timer = 0
        self.frame_index = 0
        self.frame_timer = 0
        self.frame_duration = 0.15  # Frame change interval
    
    def _load_flowey_sprites(self):
        """
        Load Flowey animation frames from sprite sheet
        Extracts 8 frames in a row, applies colorkey, scales up 5x
        """
        flowey_sheet = pygame.image.load("assets/images/flower_undertale.png")
        self.flowey_frames = []
        
        for i in range(FLOWEY_FRAMES_COUNT):
            # Calculate position in sprite sheet
            x = 1 + i * (FLOWEY_FRAME_WIDTH + FLOWEY_FRAME_SPACING)
            y = 397
            
            # Extract frame
            frame = flowey_sheet.subsurface(pygame.Rect(x, y, FLOWEY_FRAME_WIDTH, FLOWEY_FRAME_HEIGHT))
            frame = frame.copy()
            
            # Remove purple background and scale
            frame.set_colorkey((195, 134, 255))
            frame = pygame.transform.scale(frame, (FLOWEY_FRAME_WIDTH * 5, FLOWEY_FRAME_HEIGHT * 5))
            
            self.flowey_frames.append(frame)
        
        # Animation state
        self.flowey_frame_index = 0
        self.flowey_frame_timer = 0
        self.flowey_frame_duration = 0.1
        self.flowey_visible = False
        
        # Center on screen with slight offset
        self.flowey_pos = (
            WINDOW_WIDTH // 2 - (FLOWEY_FRAME_WIDTH * 5) // 2 + 14,
            WINDOW_HEIGHT // 2 - (FLOWEY_FRAME_HEIGHT * 5) // 2 - 10
        )
    
    def _extract_sprites(self, coords):
        """
        Extract and prepare sprites from sprite sheet
        Removes purple colorkey, converts to alpha, scales down then up for clean rendering
        """
        sprites = []
        for x1, y1, x2, y2 in coords:
            # Get sprite dimensions
            width = x2 - x1
            height = y2 - y1
            
            # Extract sprite from sheet
            sprite = self.sprite_sheet.subsurface(pygame.Rect(x1, y1, width, height))
            sprite = sprite.copy()
            
            # Remove purple background and enable alpha transparency
            sprite.set_colorkey((195, 134, 255))
            sprite = sprite.convert_alpha()
            
            # Scale: reduce by 10, multiply by 3 (gives cleaner edges than direct scaling)
            new_width = (width // 10) * 3
            new_height = (height // 10) * 3
            sprite = pygame.transform.scale(sprite, (new_width, new_height))
            
            sprites.append(sprite)
        return sprites

    def handle_events(self):
        """Handle input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self, dt):
        """Update game state"""
        self.elapsed_time += dt
        
        self._update_music()
        self._update_trembles(dt)
        self._update_particles(dt)
        self._update_character_animation(dt)
        self._update_flowey_animation(dt)

    def _update_music(self):
        """Start music after delay"""
        if self.elapsed_time >= MUSIC_DELAY and not self.music_started:
            pygame.mixer.music.play(-1)
            self.music_started = True

    def _update_trembles(self, dt):
        """Handle button trembling and explosion"""
        if not self.music_started:
            return
        
        if TREMBLE_START <= self.elapsed_time < EXPLOSION_START:
            self._apply_trembles()
        elif self.elapsed_time >= EXPLOSION_START and not self.button_exploded:
            self._trigger_explosion()
        else:
            self.screen_shake_offset = (0, 0)

    def _apply_trembles(self):
        """
        Apply growing trembling effect to button and screen
        Amplitude increases linearly from 0 to 20px over TREMBLE_DURATION
        """
        elapsed = self.elapsed_time - TREMBLE_START
        amplitude = (elapsed / TREMBLE_DURATION) * 20
        
        # Random offset within amplitude range
        offset_x = random.randint(-int(amplitude), int(amplitude))
        offset_y = random.randint(-int(amplitude), int(amplitude))
        
        # Apply to button and screen
        self.play_button.x = self.play_button_base.x + offset_x
        self.play_button.y = self.play_button_base.y + offset_y
        self.screen_shake_offset = (offset_x, offset_y)

    def _trigger_explosion(self):
        """
        Trigger button explosion effect
        Creates 15 particles radiating outward at random angles and speeds
        Shows Flowey character as the button disappears
        """
        self.button_exploded = True
        self.flowey_visible = True
        
        # Spawn particles in all directions
        for _ in range(15):
            angle = random.uniform(0, 6.28)  # Full circle in radians
            speed = random.uniform(200, 400)  # Pixels per second
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            
            self.particles.append({
                'x': self.play_button_base.centerx,
                'y': self.play_button_base.centery,
                'vx': vx,
                'vy': vy,
                'lifetime': 1.5
            })

    def _update_particles(self, dt):
        """Update explosion particles"""
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['lifetime'] -= dt
            if p['lifetime'] <= 0:
                self.particles.remove(p)

    def _update_character_animation(self, dt):
        """
        Update character position and animation through 4 phases:
        1. Tilted run from left (with rotation)
        2. Horizontal run (upright)
        3. Arc jump
        4. Final run and exit
        """
        # Start animation when timer reaches CHARACTER_START
        if self.elapsed_time < CHARACTER_START:
            return
        
        if not self.character_visible:
            self.character_visible = True
            self.character_phase = 1
            self.phase_timer = 0
        
        self.phase_timer += dt
        
        # Update sprite frame animation (cycles through 3 frames)
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % 3
        
        # ===== PHASE 1: Entry with tilt (0, 340) -> (310, 325) =====
        if self.character_phase == 1:
            progress = min(self.phase_timer / PHASE1_DURATION, 1.0)
            self.character_pos = (
                progress * 310,
                362 - progress * 37  # Drop 37px from start to end
            )
            if progress >= 1.0:
                self.character_phase = 2
                self.phase_timer = 0
        
        # ===== PHASE 2: Ground run (305, 321) -> (534, 321) =====
        elif self.character_phase == 2:
            progress = min(self.phase_timer / PHASE2_DURATION, 1.0)
            self.character_pos = (
                305 + progress * 229,  # 534 - 305
                321
            )
            if progress >= 1.0:
                self.character_phase = 3
                self.phase_timer = 0
        
        # ===== PHASE 3: Jump arc (534, 321) to (731, 321) =====
        elif self.character_phase == 3:
            progress = min(self.phase_timer / PHASE3_DURATION, 1.0)
            arc_height = 100
            self.character_pos = (
                534 + progress * 197,  # 731 - 534
                321 - math.sin(progress * math.pi) * arc_height
            )
            if progress >= 1.0:
                self.character_phase = 4
                self.phase_timer = 0
        
        # ===== PHASE 4: Final run (731, 322) -> (1056, 326) then disappear =====
        elif self.character_phase == 4:
            progress = min(self.phase_timer / PHASE4_DURATION, 1.0)
            self.character_pos = (
                731 + progress * 325,  # 1056 - 731
                322 + progress * 4  # Slight rise
            )
            if progress >= 1.0:
                self.character_phase = 5
                self.character_visible = False
    
    def _update_flowey_animation(self, dt):
        """Update Flowey animation frames"""
        if not self.flowey_visible:
            return
        
        self.flowey_frame_timer += dt
        if self.flowey_frame_timer >= self.flowey_frame_duration:
            self.flowey_frame_timer = 0
            self.flowey_frame_index = (self.flowey_frame_index + 1) % FLOWEY_FRAMES_COUNT

    def render(self):
        """Render game"""
        self._render_background()
        
        if not self.button_exploded:
            self._render_button()
        
        self._render_flowey()
        self._render_character()
        self._render_particles()
        
        pygame.display.flip()

    def _render_background(self):
        """Render background with shake effect"""
        shake_x, shake_y = self.screen_shake_offset
        self.screen.blit(self.bg, (shake_x, shake_y))

    def _render_button(self):
        """Render PLAY button"""
        pygame.draw.rect(self.screen, FEATURE_COLOR, self.play_button, border_radius=8)
        text = self.font.render("PLAY", True, (255, 255, 255))
        text_rect = text.get_rect(center=self.play_button.center)
        self.screen.blit(text, text_rect)

    def _render_character(self):
        """
        Render character with appropriate sprite and transformations
        Phase 1: Tilted sprite (rotated -80°)
        Phases 2-4: Upright sprites
        """
        if not self.character_visible:
            return
        
        # Phase 1: Tilted run with rotation
        if self.character_phase == 1:
            sprite = self.phase1_sprites[self.frame_index]
            rotated = pygame.transform.rotate(sprite, -80)
            rect = rotated.get_rect(midbottom=(int(self.character_pos[0]), int(self.character_pos[1])))
            self.screen.blit(rotated, rect)
        # Phases 2-4: Upright run
        else:
            sprite = self.phase2_sprites[self.frame_index]
            pos_x = int(self.character_pos[0])
            pos_y = int(self.character_pos[1]) - sprite.get_height()
            self.screen.blit(sprite, (pos_x, pos_y))
    
    def _render_flowey(self):
        """Render Flowey animation"""
        if self.flowey_visible:
            self.screen.blit(self.flowey_frames[self.flowey_frame_index], self.flowey_pos)

    def _render_particles(self):
        """Render explosion particles"""
        for p in self.particles:
            pygame.draw.circle(self.screen, FEATURE_COLOR, (int(p['x']), int(p['y'])), 5)

    def run(self):
        """Main game loop"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)
