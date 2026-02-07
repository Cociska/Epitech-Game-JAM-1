"""
my_hunter - it's not a bug, it's a feature
A Pygame-based click game where players eliminate 13 animated mice.
Clicking Flowey after all mice are defeated triggers an ending sequence with progressive fade.
"""

import sys
import random
import math
import array
import pygame

# Import configuration and renderer
from config import *
from renderer import Renderer


class Game:
    """Main game engine managing all game logic and state"""

    def __init__(self):
        """Initialize pygame, load assets, and set up game state"""
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Core game state
        self.running = True
        self.elapsed_time = 0.0
        self.score = 0

        # Game phase flags
        self.music_started = False
        self.button_exploded = False
        self.game_ending = False
        self.end_darkening_progress = 0.0

        # Initialize all game systems
        self._init_ui()
        self._load_assets()
        self._load_character_sprites()
        self._load_flowey_sprites()
        self._init_mice()

    def _init_ui(self):
        """
        Initialize UI elements (button, fonts, particle system)
        """
        # Play button (centered)
        self.play_button = pygame.Rect(
            WINDOW_WIDTH // 2 - PLAY_BUTTON_WIDTH // 2,
            WINDOW_HEIGHT // 2 - PLAY_BUTTON_HEIGHT // 2,
            PLAY_BUTTON_WIDTH,
            PLAY_BUTTON_HEIGHT
        )
        self.play_button_base = self.play_button.copy()

        # Fonts for UI text
        self.fonts = {
            'button': pygame.font.Font(None, FONT_BUTTON_SIZE),
            'score': pygame.font.Font(None, FONT_SCORE_SIZE)
        }

        # Renderer system
        self.renderer = Renderer(self.screen, self.fonts)

        # Particle effects
        self.particles = []

        # Screen shake offset
        self.screen_shake_offset = (0, 0)

    def _init_mice(self):
        """Initialize mouse spawning system"""
        self.mice = []              # Active mice entities
        self.last_spawn_time = 0.0  # Time of last spawn
        self.mice_spawned = 0       # Total spawned so far

    def _load_assets(self):
        """Load all game assets (images and audio)"""
        # Background image
        self.bg = pygame.image.load(SPRITE_BACKGROUND_PATH)
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))

        # Background music
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)

        # Sound effects (with synthetic fallback if not found)
        self.squeak_sound = self._load_sound(
            SOUND_SQUEAK_PATH,
            SQUEAK_VOLUME,
            self._create_squeak_sound
        )
        self.damage_sound = self._load_sound(
            SOUND_DAMAGE_PATH,
            DAMAGE_VOLUME,
            self._create_damage_sound
        )
        self.flowey_hit_sound = self._load_sound(
            SOUND_FLOWEY_HIT_PATH,
            HITFLOWEY_VOLUME
        )
        self.flowey_laugh_sound = self._load_sound(
            SOUND_FLOWEY_LAUGH_PATH,
            LAUGH_VOLUME
        )

    def _load_sound(self, path, volume, fallback=None):
        """
        Load a sound file with optional fallback to synthetic generation
        
        Args:
            path: File path to sound
            volume: Volume level (0.0-1.0)
            fallback: Optional function to generate synthetic sound
            
        Returns:
            pygame.mixer.Sound object or None
        """
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(volume)
            return sound
        except:
            # Fall back to synthetic generation if file not found
            return fallback() if fallback else None

    def _load_character_sprites(self):
        """Load mouse sprite animations from sprite sheet"""
        # Load sprite sheet
        self.sprite_sheet = pygame.image.load(SPRITE_MOUSE_SHEET_PATH)

        # Phase 1: Tilted entry animation (3 frames)
        self.phase1_sprites = self._extract_sprites(MOUSE_PHASE1_COORDS)

        # Phases 2-4: Upright running animation (3 frames)
        self.phase2_sprites = self._extract_sprites(MOUSE_PHASE2_COORDS)

        # Animation timing
        self.frame_duration = MOUSE_FRAME_DURATION

    def _load_flowey_sprites(self):
        """Load and process Flowey character animation frames"""
        flowey_sheet = pygame.image.load(SPRITE_FLOWEY_PATH)
        self.flowey_frames = []

        # Extract all 8 animation frames from sheet
        for i in range(FLOWEY_FRAMES_COUNT):
            # Calculate sprite position in sheet
            x = 1 + i * (FLOWEY_FRAME_WIDTH + FLOWEY_FRAME_SPACING)
            y = 397

            # Extract frame subsurface
            frame = flowey_sheet.subsurface(
                pygame.Rect(x, y, FLOWEY_FRAME_WIDTH, FLOWEY_FRAME_HEIGHT)
            ).copy()

            # Remove purple background
            frame.set_colorkey(SPRITE_COLORKEY)

            # Scale up 5x for visibility
            frame = pygame.transform.scale(
                frame,
                (FLOWEY_FRAME_WIDTH * FLOWEY_SCALE, FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE)
            )

            self.flowey_frames.append(frame)

        # Flowey animation state
        self.flowey_visible = False
        self.flowey_frame_index = 0
        self.flowey_frame_timer = 0.0
        self.flowey_frame_duration = FLOWEY_FRAME_DURATION

        # Center Flowey on screen
        flowey_width = FLOWEY_FRAME_WIDTH * FLOWEY_SCALE
        flowey_height = FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE
        self.flowey_pos = (
            WINDOW_WIDTH // 2 - flowey_width // 2 + 14,
            WINDOW_HEIGHT // 2 - flowey_height // 2 - 10
        )

        # Flowey clickable hitbox
        self.flowey_hitbox = pygame.Rect(
            self.flowey_pos[0],
            self.flowey_pos[1],
            flowey_width,
            flowey_height
        )

    def _extract_sprites(self, coords):
        """
        Extract and process sprites from sprite sheet
        Handles colorkey removal and alpha transparency
        
        Args:
            coords: List of (x1, y1, x2, y2) rectangles to extract
            
        Returns:
            List of processed pygame.Surface objects
        """
        sprites = []
        for x1, y1, x2, y2 in coords:
            # Calculate dimensions
            width, height = x2 - x1, y2 - y1

            # Extract sprite from sheet
            sprite = self.sprite_sheet.subsurface(
                pygame.Rect(x1, y1, width, height)
            ).copy()

            # Remove purple background color
            sprite.set_colorkey(SPRITE_COLORKEY)

            # Convert to surface with alpha support
            sprite = sprite.convert_alpha()

            # Scale down for cleaner rendering (30% of original)
            scale_factor = 3 / 10
            sprite = pygame.transform.scale(
                sprite,
                (int(width * scale_factor), int(height * scale_factor))
            )

            sprites.append(sprite)

        return sprites

    # =====================
    # SOUND SYNTHESIS
    # =====================

    def _create_squeak_sound(self):
        """
        Generate 800Hz squeak sound with fade-out envelope
        Used as fallback when sqek.mp3 is not found
        """
        samples = self._generate_sine_wave(800, 22050, 0.1)
        self._apply_fadeout(samples, 0.7)
        return self._make_sound(samples, SQUEAK_VOLUME)

    def _create_damage_sound(self):
        """
        Generate falling pitch sound (600Hz → 200Hz) like Undertale damage
        Used as fallback when damage audio file is not found
        """
        sample_rate = 22050
        duration = 0.15
        samples = []

        # Generate samples with frequency falling over time
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            freq = 600 - 400 * (t / duration)  # Linear fall from 600 to 200
            sample = int(32767 * 0.5 * math.sin(2 * math.pi * freq * t))
            samples.append(sample)

        # Apply fade-out
        self._apply_fadeout(samples, 0.6)
        return self._make_sound(samples, DAMAGE_VOLUME)

    def _generate_sine_wave(self, freq, sample_rate, duration):
        """
        Generate sine wave samples at given frequency
        
        Args:
            freq: Frequency in Hz
            sample_rate: Sample rate in Hz (typically 22050)
            duration: Duration in seconds
            
        Returns:
            List of 16-bit audio samples
        """
        return [
            int(32767 * 0.5 * math.sin(2 * math.pi * freq * i / sample_rate))
            for i in range(int(sample_rate * duration))
        ]

    def _apply_fadeout(self, samples, fade_start_ratio):
        """
        Apply exponential fade-out to audio samples
        
        Args:
            samples: List of samples to modify in-place
            fade_start_ratio: When to start fade (0.0-1.0, e.g. 0.7 = start at 70%)
        """
        fade_start = int(fade_start_ratio * len(samples))
        for i in range(fade_start, len(samples)):
            # Linearly decrease amplitude
            fade = 1 - (i - fade_start) / (len(samples) - fade_start)
            samples[i] = int(samples[i] * fade)

    def _make_sound(self, samples, volume):
        """
        Convert audio sample array to pygame Sound object
        
        Args:
            samples: List of 16-bit samples
            volume: Volume level (0.0-1.0)
            
        Returns:
            pygame.mixer.Sound object
        """
        sound = pygame.sndarray.make_sound(array.array('h', samples))
        sound.set_volume(volume)
        return sound

    # =====================
    # INPUT HANDLING
    # =====================

    def handle_events(self):
        """Process user input events (quit, mouse clicks)"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Left mouse click
                self._handle_click(event.pos)

    def _handle_click(self, pos):
        """
        Handle mouse click events for both Flowey and mice
        
        Args:
            pos: (x, y) position of click
        """
        # Check Flowey click (only during gameplay, not ending)
        if self.flowey_visible and not self.game_ending and self.flowey_hitbox.collidepoint(pos):
            # If mice still spawning or alive, just play hit sound
            if len(self.mice) > 0 or self.mice_spawned < MICE_PER_20SEC:
                if self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            # If all mice defeated, start ending sequence
            elif self.mice_spawned >= MICE_PER_20SEC and not any(m['visible'] for m in self.mice):
                self._start_ending()
            return

        # Check mouse clicks
        for mouse in self.mice[:]:
            if mouse['hitbox'] and mouse['hitbox'].collidepoint(pos):
                self.score += 1
                self.mice.remove(mouse)
                if self.squeak_sound:
                    self.squeak_sound.play()
                break

    # =====================
    # UPDATE LOGIC
    # =====================

    def update(self, dt):
        """
        Update game state for one frame
        
        Args:
            dt: Delta time (seconds since last frame)
        """
        if self.game_ending:
            self._update_ending(dt)
        else:
            self._update_normal(dt)

    def _update_normal(self, dt):
        """Update during normal gameplay"""
        self.elapsed_time += dt
        self._update_music()
        self._update_button_sequence(dt)
        self._update_particles(dt)
        self._update_mice_spawning()
        self._update_mice_animation(dt)
        self._update_flowey_animation(dt)

    def _update_music(self):
        """Start background music after initial delay"""
        if self.elapsed_time >= MUSIC_DELAY and not self.music_started:
            pygame.mixer.music.play(-1)  # Loop indefinitely
            self.music_started = True

    def _update_button_sequence(self, dt):
        """
        Handle button animation sequence: trembling then explosion
        
        This creates visual feedback before Flowey appears:
        1. Trembling effect (growing amplitude)
        2. Explosion with particles
        3. Flowey appears
        """
        if not self.music_started:
            return

        # Phase 1: Button trembling
        if TREMBLE_START <= self.elapsed_time < EXPLOSION_START:
            elapsed = self.elapsed_time - TREMBLE_START
            # Amplitude increases linearly from 0 to TREMBLE_MAX_AMPLITUDE
            amplitude = (elapsed / TREMBLE_DURATION) * TREMBLE_MAX_AMPLITUDE

            # Random offset within amplitude range
            offset = (
                random.randint(-int(amplitude), int(amplitude)),
                random.randint(-int(amplitude), int(amplitude))
            )

            # Apply trembling to button and screen
            self.play_button.topleft = (
                self.play_button_base.x + offset[0],
                self.play_button_base.y + offset[1]
            )
            self.screen_shake_offset = offset

        # Phase 2: Explosion triggers
        elif self.elapsed_time >= EXPLOSION_START and not self.button_exploded:
            self._trigger_explosion()

        # Phase 3: Reset to normal
        else:
            self.screen_shake_offset = (0, 0)

    def _trigger_explosion(self):
        """
        Trigger button explosion effect with particles and character reveal
        """
        self.button_exploded = True
        self.flowey_visible = True

        # Spawn particles radiating outward
        for _ in range(EXPLOSION_PARTICLES):
            angle = random.uniform(0, 6.28)  # Random angle (0-2π)
            speed = random.uniform(*PARTICLE_SPEED_RANGE)

            self.particles.append({
                'x': self.play_button_base.centerx,
                'y': self.play_button_base.centery,
                'vx': speed * math.cos(angle),
                'vy': speed * math.sin(angle),
                'lifetime': PARTICLE_LIFETIME
            })

    def _update_particles(self, dt):
        """
        Update explosion particles (movement and fade-out)
        
        Args:
            dt: Delta time in seconds
        """
        for p in self.particles[:]:
            # Update position based on velocity
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt

            # Decrease lifetime
            p['lifetime'] -= dt

            # Remove expired particles
            if p['lifetime'] <= 0:
                self.particles.remove(p)

    def _update_mice_spawning(self):
        """
        Spawn new mice at randomized intervals
        Spawns a total of MICE_PER_20SEC mice, no more
        """
        # Don't spawn before start time
        if self.elapsed_time < MICE_START:
            return

        # Don't spawn more than limit
        if self.mice_spawned >= MICE_PER_20SEC:
            return

        # Calculate interval with ±30% randomness
        interval = MICE_SPAWN_INTERVAL * random.uniform(*MICE_SPAWN_RANDOMNESS)

        # Spawn new mouse when interval elapsed
        if self.elapsed_time - self.last_spawn_time >= interval:
            self.mice.append({
                'phase': 1,              # Starting phase
                'phase_timer': 0.0,      # Time in current phase
                'frame_index': 0,        # Current animation frame
                'frame_timer': 0.0,      # Time until next frame
                'pos': (0, 340),         # Starting position
                'hitbox': None,          # Collision box (updated each frame)
                'visible': True          # Is this mouse visible
            })
            self.last_spawn_time = self.elapsed_time
            self.mice_spawned += 1

    def _update_mice_animation(self, dt):
        """
        Update all active mice: movement, animation, hitboxes
        
        Args:
            dt: Delta time in seconds
        """
        for mouse in self.mice:
            if not mouse['visible']:
                continue

            # Increment phase timer (tracks progress through current phase)
            mouse['phase_timer'] += dt

            # Increment frame timer (for animation frames)
            mouse['frame_timer'] += dt
            if mouse['frame_timer'] >= self.frame_duration:
                mouse['frame_timer'] = 0
                mouse['frame_index'] = (mouse['frame_index'] + 1) % 3

            # Update position through 4 phases
            self._update_mouse_phase(mouse)

            # Update collision box based on current position
            self._update_mouse_hitbox(mouse)

    def _update_mouse_phase(self, mouse):
        """
        Update mouse position through 4 animation phases
        Each phase has different movement pattern
        
        Args:
            mouse: Mouse entity dict to update
        """
        phase = mouse['phase']
        progress = min(mouse['phase_timer'] / PHASE_DURATIONS[phase - 1], 1.0)

        # Phase 1: Tilted entry from left (running while falling)
        if phase == 1:
            mouse['pos'] = (
                progress * PHASE1_X_END,
                362 - progress * PHASE1_ARC
            )
            if progress >= 1.0:
                mouse['phase'] = 2
                mouse['phase_timer'] = 0

        # Phase 2: Ground run (horizontal movement)
        elif phase == 2:
            mouse['pos'] = (
                PHASE2_X_RANGE[0] + progress * (PHASE2_X_RANGE[1] - PHASE2_X_RANGE[0]),
                321
            )
            if progress >= 1.0:
                mouse['phase'] = 3
                mouse['phase_timer'] = 0

        # Phase 3: Jump arc (parabolic jump)
        elif phase == 3:
            arc = math.sin(progress * math.pi) * PHASE3_ARC_HEIGHT
            mouse['pos'] = (
                PHASE3_X_RANGE[0] + progress * (PHASE3_X_RANGE[1] - PHASE3_X_RANGE[0]),
                321 - arc
            )
            if progress >= 1.0:
                mouse['phase'] = 4
                mouse['phase_timer'] = 0

        # Phase 4: Final run and exit
        elif phase == 4:
            mouse['pos'] = (
                731 + progress * (PHASE4_X_END - 731),
                322 + progress * PHASE4_Y_OFFSET
            )
            if progress >= 1.0:
                # Mouse has escaped off-screen
                mouse['visible'] = False
                if self.damage_sound:
                    self.damage_sound.play()  # Play escape sound

    def _update_mouse_hitbox(self, mouse):
        """
        Update collision box for a single mouse
        Must be updated each frame as mouse position changes
        
        Args:
            mouse: Mouse entity dict to update
        """
        if not mouse['visible']:
            mouse['hitbox'] = None
            return

        frame_idx = mouse['frame_index']

        # Phase 1: Use rotated sprite for hitbox
        if mouse['phase'] == 1:
            sprite = self.phase1_sprites[frame_idx]
            rotated = pygame.transform.rotate(sprite, -80)
            mouse['hitbox'] = rotated.get_rect(
                midbottom=(int(mouse['pos'][0]), int(mouse['pos'][1]))
            )

        # Phases 2-4: Use upright sprite hitbox
        else:
            sprite = self.phase2_sprites[frame_idx]
            mouse['hitbox'] = pygame.Rect(
                int(mouse['pos'][0]),
                int(mouse['pos'][1]) - sprite.get_height(),
                sprite.get_width(),
                sprite.get_height()
            )

    def _update_flowey_animation(self, dt):
        """
        Update Flowey animation frame index
        
        Args:
            dt: Delta time in seconds
        """
        if not self.flowey_visible:
            return

        self.flowey_frame_timer += dt
        if self.flowey_frame_timer >= self.flowey_frame_duration:
            self.flowey_frame_timer = 0
            self.flowey_frame_index = (self.flowey_frame_index + 1) % FLOWEY_FRAMES_COUNT

    def _start_ending(self):
        """
        Trigger game ending sequence:
        - Stop background music
        - Play laugh sound
        - Begin darkening effect
        """
        self.game_ending = True
        self.end_darkening_progress = 0.0
        pygame.mixer.music.stop()
        if self.flowey_laugh_sound:
            self.flowey_laugh_sound.play()

    def _update_ending(self, dt):
        """
        Update game during ending sequence
        - Progress darkening effect
        - Update Flowey animation
        - Exit when laugh finishes
        
        Args:
            dt: Delta time in seconds
        """
        self.elapsed_time += dt

        # Update Flowey animation
        self._update_flowey_animation(dt)

        # Progress darkening effect (0.0 to 1.0 over DARKENING_DURATION)
        self.end_darkening_progress = min(
            self.end_darkening_progress + dt / DARKENING_DURATION,
            1.0
        )

        # Exit when laugh sound finishes playing
        if self.flowey_laugh_sound and not pygame.mixer.get_busy():
            self.running = False

    # =====================
    # RENDERING
    # =====================

    def render(self):
        """
        Render a complete frame with all game elements
        Uses Renderer class for modular rendering
        """
        self.renderer.render_frame(
            background=self.bg,
            button_rect=self.play_button,
            button_exploded=self.button_exploded,
            particles=self.particles,
            flowey_frames=self.flowey_frames,
            flowey_frame_index=self.flowey_frame_index,
            flowey_pos=self.flowey_pos,
            mice=self.mice,
            phase1_sprites=self.phase1_sprites,
            phase2_sprites=self.phase2_sprites,
            score=self.score,
            flowey_visible=self.flowey_visible,
            darkening_progress=self.end_darkening_progress,
            screen_shake_offset=self.screen_shake_offset
        )

    # =====================
    # MAIN LOOP
    # =====================

    def run(self):
        """Main game loop"""
        while self.running:
            # Calculate frame delta time
            dt = self.clock.tick(FPS) / 1000.0

            # Update game state
            self.handle_events()
            self.update(dt)

            # Render frame
            self.render()

        # Cleanup
        pygame.quit()
        sys.exit(0)
