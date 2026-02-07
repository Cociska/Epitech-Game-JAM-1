"""
my_hunter - it's not a bug, it's a feature
Undertale-inspired click game: defeat 13 mice, face Flowey in round 2.
"""

import sys
import random
import math
import array
import pygame
from config import *
from renderer import Renderer


class SoundGenerator:
    """Generates synthetic sound effects as fallback"""

    @staticmethod
    def sine_wave(freq, duration, sample_rate=22050):
        """Generate sine wave samples"""
        samples = int(sample_rate * duration)
        return [int(32767 * 0.5 * math.sin(2 * math.pi * freq * i / sample_rate))
                for i in range(samples)]

    @staticmethod
    def create_squeak():
        """800Hz squeak with fade-out"""
        samples = SoundGenerator.sine_wave(800, 0.1)
        SoundGenerator.apply_fadeout(samples, 0.7)
        return SoundGenerator.make_sound(samples, SQUEAK_VOLUME)

    @staticmethod
    def create_damage():
        """600Hz→200Hz falling pitch (Undertale-like)"""
        sample_rate = 22050
        samples = []
        for i in range(int(sample_rate * 0.15)):
            t = i / sample_rate
            freq = 600 - 400 * (t / 0.15)
            samples.append(int(32767 * 0.5 * math.sin(2 * math.pi * freq * t)))
        SoundGenerator.apply_fadeout(samples, 0.6)
        return SoundGenerator.make_sound(samples, DAMAGE_VOLUME)

    @staticmethod
    def apply_fadeout(samples, fade_ratio):
        """Linear fade-out from fade_ratio point"""
        fade_start = int(fade_ratio * len(samples))
        for i in range(fade_start, len(samples)):
            fade = 1 - (i - fade_start) / (len(samples) - fade_start)
            samples[i] = int(samples[i] * fade)

    @staticmethod
    def make_sound(samples, volume):
        """Convert samples to pygame Sound"""
        sound = pygame.sndarray.make_sound(array.array('h', samples))
        sound.set_volume(volume)
        return sound


class AnimatedText:
    """Manages animated text display"""
    
    def __init__(self, text):
        self.text = text
        self.started = False
        self.start_time = 0.0
        self.finish_time = 0.0
        self.displayed_length = 0

    def update(self, elapsed_time):
        """Update text animation"""
        if not self.started:
            return False
        
        if elapsed_time < self.finish_time:
            duration = self.finish_time - self.start_time
            progress = (elapsed_time - self.start_time) / duration
            self.displayed_length = int(progress * len(self.text))
        else:
            self.displayed_length = len(self.text)
        
        return elapsed_time >= self.finish_time

    def get_displayed(self):
        """Get current displayed text"""
        return self.text[:self.displayed_length] if self.started else None


class Game:
    """Main game engine"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Core state
        self.running = True
        self.elapsed_time = 0.0
        self.score = 0

        # Load assets
        self._init_ui()
        self._load_assets()
        self._load_sprites()
        self._init_game_state()

    def _init_ui(self):
        """Initialize UI and renderer"""
        self.play_button = pygame.Rect(
            WINDOW_WIDTH // 2 - PLAY_BUTTON_WIDTH // 2,
            WINDOW_HEIGHT // 2 - PLAY_BUTTON_HEIGHT // 2,
            PLAY_BUTTON_WIDTH, PLAY_BUTTON_HEIGHT
        )
        self.play_button_base = self.play_button.copy()

        self.fonts = {
            'button': pygame.font.Font(None, FONT_BUTTON_SIZE),
            'score': pygame.font.Font(None, FONT_SCORE_SIZE),
            'text': pygame.font.Font(None, 36)
        }
        self.renderer = Renderer(self.screen, self.fonts)
        self.particles = []
        self.screen_shake_offset = (0, 0)

    def _load_assets(self):
        """Load images and audio"""
        self.bg = pygame.image.load(SPRITE_BACKGROUND_PATH)
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        gameover_img = pygame.image.load(SPRITE_GAMEOVER_PATH)
        size = gameover_img.get_size()
        self.game_over_image = pygame.transform.scale(gameover_img, (size[0] * 5, size[1] * 5))

        # Load heart sprite
        hearts_sheet = pygame.image.load(SPRITE_HEARTS_PATH)
        heart = hearts_sheet.subsurface(pygame.Rect(18, 39, 18, 17)).copy().convert_alpha()
        for color in ((138, 90, 157), (255, 255, 255), (195, 134, 255)):
            pixels = pygame.PixelArray(heart)
            pixels.replace(color, (0, 0, 0, 0))
            del pixels
        self.heart_full = pygame.transform.scale(heart, (18 * 5, 17 * 5))

        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)

        # Load or generate sounds
        self.squeak_sound = self._load_sound(SOUND_SQUEAK_PATH, SQUEAK_VOLUME, SoundGenerator.create_squeak)
        self.damage_sound = self._load_sound(SOUND_DAMAGE_PATH, DAMAGE_VOLUME, SoundGenerator.create_damage)
        self.flowey_hit_sound = self._load_sound(SOUND_FLOWEY_HIT_PATH, HITFLOWEY_VOLUME)
        self.flowey_laugh_sound = self._load_sound(SOUND_FLOWEY_LAUGH_PATH, LAUGH_VOLUME)
        self.sans_talking_sound = self._load_sound(SOUND_SANS_TALKING_PATH, 1.0)

    def _load_sound(self, path, volume, fallback=None):
        """Load sound with fallback"""
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(volume)
            return sound
        except:
            return fallback() if fallback else None

    def _load_sprites(self):
        """Load and process sprite sheets"""
        # Load mouse sprites
        sheet = pygame.image.load(SPRITE_MOUSE_SHEET_PATH)
        self.phase1_sprites = self._extract_sprites(sheet, MOUSE_PHASE1_COORDS)
        self.phase2_sprites = self._extract_sprites(sheet, MOUSE_PHASE2_COORDS)

        # Load Flowey
        flowey_sheet = pygame.image.load(SPRITE_FLOWEY_PATH)
        self.flowey_frames = []
        for i in range(FLOWEY_FRAMES_COUNT):
            x = 1 + i * (FLOWEY_FRAME_WIDTH + FLOWEY_FRAME_SPACING)
            y = 397
            frame = flowey_sheet.subsurface(pygame.Rect(x, y, FLOWEY_FRAME_WIDTH, FLOWEY_FRAME_HEIGHT)).copy()
            frame.set_colorkey(SPRITE_COLORKEY)
            frame = pygame.transform.scale(frame, (FLOWEY_FRAME_WIDTH * FLOWEY_SCALE, FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE))
            self.flowey_frames.append(frame)

        self.flowey_frame_index = 0
        self.flowey_frame_timer = 0.0
        fw = FLOWEY_FRAME_WIDTH * FLOWEY_SCALE
        fh = FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE
        self.flowey_pos = (WINDOW_WIDTH // 2 - fw // 2 + 14, WINDOW_HEIGHT // 2 - fh // 2 - 10)
        self.flowey_hitbox = pygame.Rect(self.flowey_pos[0], self.flowey_pos[1], fw, fh)

    def _extract_sprites(self, sheet, coords):
        """Extract sprites from sheet"""
        sprites = []
        for x1, y1, x2, y2 in coords:
            sprite = sheet.subsurface(pygame.Rect(x1, y1, x2 - x1, y2 - y1)).copy()
            sprite.set_colorkey(SPRITE_COLORKEY)
            sprite = sprite.convert_alpha()
            sprite = pygame.transform.scale(sprite, (int((x2-x1) * 0.3), int((y2-y1) * 0.3)))
            sprites.append(sprite)
        return sprites

    def _init_game_state(self):
        """Initialize all game state variables"""
        # Button/explosion
        self.music_started = False
        self.button_exploded = False

        # Mice
        self.mice = []
        self.last_spawn_time = 0.0
        self.mice_spawned = 0

        # Round system
        self.current_round = 1
        self.round1_complete = False
        self.round1_complete_time = 0.0
        self.show_game_over = False

        # Flowey health
        self.flowey_health = 3  # Start with 3 hearts

        # Texts
        self.but_it_refused = AnimatedText("But it refused")
        self.final_text = AnimatedText("I didn't say my last word..")
        self.final_text2 = AnimatedText("Remember me..")

        # Ending
        self.game_ending = False
        self.end_darkening_progress = 0.0

    def handle_events(self):
        """Process input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def _handle_click(self, pos):
        """Handle clicks on Flowey or mice"""
        # Only allow Flowey click if visible and not ending
        if self.button_exploded and self.flowey_hitbox.collidepoint(pos) and not self.game_ending:
            if self.current_round == 1:
                if self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            else:  # Round 2
                alive_mice = [m for m in self.mice if m['visible']]
                if len(alive_mice) == 0 and self.mice_spawned >= ROUND2_MICE_COUNT:
                    self.flowey_health -= 1
                    if self.flowey_hit_sound:
                        self.flowey_hit_sound.play()
                    if self.flowey_health <= 0:
                        self._start_ending()
                elif self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            return

        for mouse in self.mice[:]:
            if mouse['hitbox'] and mouse['hitbox'].collidepoint(pos):
                self.score += 1
                self.mice.remove(mouse)
                if self.squeak_sound:
                    self.squeak_sound.play()
                break

    def update(self, dt):
        """Update game state"""
        self.elapsed_time += dt

        if self.game_ending:
            self._update_ending(dt)
        else:
            self._update_gameplay(dt)

    def _update_gameplay(self, dt):
        """Update during normal gameplay"""
        # Music
        if self.elapsed_time >= MUSIC_DELAY and not self.music_started:
            pygame.mixer.music.play(-1)
            self.music_started = True

        # Button sequence
        if self.music_started:
            if TREMBLE_START <= self.elapsed_time < EXPLOSION_START:
                elapsed = self.elapsed_time - TREMBLE_START
                amp = (elapsed / TREMBLE_DURATION) * TREMBLE_MAX_AMPLITUDE
                offset = (random.randint(-int(amp), int(amp)), random.randint(-int(amp), int(amp)))
                self.play_button.topleft = (self.play_button_base.x + offset[0], self.play_button_base.y + offset[1])
                self.screen_shake_offset = offset
            elif self.elapsed_time >= EXPLOSION_START and not self.button_exploded:
                self._trigger_explosion()
            else:
                self.screen_shake_offset = (0, 0)

        # Particles, mice, Flowey
        self._update_particles(dt)
        self._update_mice(dt)
        self._update_flowey_animation(dt)
        self._update_round_transition(dt)

    def _trigger_explosion(self):
        """Trigger button explosion"""
        self.button_exploded = True
        for _ in range(EXPLOSION_PARTICLES):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(*PARTICLE_SPEED_RANGE)
            self.particles.append({
                'x': self.play_button_base.centerx,
                'y': self.play_button_base.centery,
                'vx': speed * math.cos(angle),
                'vy': speed * math.sin(angle),
                'lifetime': PARTICLE_LIFETIME
            })

    def _update_particles(self, dt):
        """Update explosion particles"""
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['lifetime'] -= dt
            if p['lifetime'] <= 0:
                self.particles.remove(p)

    def _update_mice(self, dt):
        """Spawn and update mice"""
        # Spawn
        if self.elapsed_time >= MICE_START:
            max_mice = ROUND1_MICE_COUNT if self.current_round == 1 else ROUND2_MICE_COUNT
            if self.mice_spawned < max_mice and (not self.round1_complete or self.current_round == 2):
                base_interval = (20.0 / (ROUND1_MICE_COUNT if self.current_round == 1 else ROUND2_MICE_COUNT))
                interval = base_interval * random.uniform(*MICE_SPAWN_RANDOMNESS)
                
                if self.elapsed_time - self.last_spawn_time >= interval:
                    speed_mult = random.uniform(*ROUND2_SPEED_VARIATION) if self.current_round == 2 else 1.0
                    self.mice.append({
                        'phase': 1, 'phase_timer': 0.0, 'frame_index': 0, 'frame_timer': 0.0,
                        'pos': (0, 340), 'hitbox': None, 'visible': True, 'speed_mult': speed_mult
                    })
                    self.last_spawn_time = self.elapsed_time
                    self.mice_spawned += 1

        # Update
        for mouse in self.mice:
            if not mouse['visible']:
                continue
            
            mouse['phase_timer'] += dt
            mouse['frame_timer'] += dt
            if mouse['frame_timer'] >= MOUSE_FRAME_DURATION:
                mouse['frame_timer'] = 0
                mouse['frame_index'] = (mouse['frame_index'] + 1) % 3

            # Phase progression
            speed_mult = mouse.get('speed_mult', 1.0)
            phase = mouse['phase']
            duration = PHASE_DURATIONS[phase - 1] / speed_mult
            progress = min(mouse['phase_timer'] / duration, 1.0)

            if phase == 1:
                mouse['pos'] = (progress * PHASE1_X_END, 362 - progress * PHASE1_ARC)
            elif phase == 2:
                mouse['pos'] = (PHASE2_X_RANGE[0] + progress * (PHASE2_X_RANGE[1] - PHASE2_X_RANGE[0]), 321)
            elif phase == 3:
                arc = math.sin(progress * math.pi) * PHASE3_ARC_HEIGHT
                mouse['pos'] = (PHASE3_X_RANGE[0] + progress * (PHASE3_X_RANGE[1] - PHASE3_X_RANGE[0]), 321 - arc)
            else:
                mouse['pos'] = (731 + progress * (PHASE4_X_END - 731), 322 + progress * PHASE4_Y_OFFSET)

            if progress >= 1.0:
                if phase < 4:
                    mouse['phase'] += 1
                    mouse['phase_timer'] = 0
                else:
                    mouse['visible'] = False
                    if self.damage_sound:
                        self.damage_sound.play()

            # Hitbox
            if mouse['visible']:
                frame = self.phase1_sprites[mouse['frame_index']] if phase == 1 else self.phase2_sprites[mouse['frame_index']]
                if phase == 1:
                    rotated = pygame.transform.rotate(frame, -80)
                    mouse['hitbox'] = rotated.get_rect(midbottom=(int(mouse['pos'][0]), int(mouse['pos'][1])))
                else:
                    mouse['hitbox'] = pygame.Rect(int(mouse['pos'][0]), int(mouse['pos'][1]) - frame.get_height(),
                                                  frame.get_width(), frame.get_height())

    def _update_flowey_animation(self, dt):
        """Update Flowey animation"""
        if not self.button_exploded:
            return
        
        # Freeze during game over
        if self.show_game_over and not self.but_it_refused.started:
            return

        self.flowey_frame_timer += dt
        if self.flowey_frame_timer >= FLOWEY_FRAME_DURATION:
            self.flowey_frame_timer = 0
            self.flowey_frame_index = (self.flowey_frame_index + 1) % FLOWEY_FRAMES_COUNT

    def _update_round_transition(self, dt):
        """Handle round 1→2 transition"""
        if self.current_round != 1:
            return

        if not self.round1_complete:
            max_mice = ROUND1_MICE_COUNT
            if self.mice_spawned >= max_mice and not any(m['visible'] for m in self.mice):
                self.round1_complete = True
                self.round1_complete_time = self.elapsed_time
                pygame.mixer.music.stop()
            return

        time_since = self.elapsed_time - self.round1_complete_time

        # Show game over after delay
        if time_since >= GAME_OVER_DELAY and not self.show_game_over:
            self.show_game_over = True

        # Start sans sound + text after game over display
        if self.show_game_over and not self.but_it_refused.started:
            if time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY:
                self.but_it_refused.started = True
                self.but_it_refused.start_time = self.elapsed_time
                if self.sans_talking_sound:
                    self.sans_talking_sound.play()
                    self.but_it_refused.finish_time = self.elapsed_time + self.sans_talking_sound.get_length()

        # Progress text and check for transition
        if self.but_it_refused.started:
            done = self.but_it_refused.update(self.elapsed_time)
            if done and time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY + SANS_TALK_DELAY:
                self._start_round2()

    def _start_round2(self):
        """Start round 2"""
        self.current_round = 2
        self.show_game_over = False
        self.mice_spawned = 0
        self.last_spawn_time = self.elapsed_time
        self.flowey_health = 3  # Reset to 3 hearts for round 2
        
        pygame.mixer.music.load(MUSIC_ROUND2_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(-1)

    def _start_ending(self):
        """Start ending sequence when Flowey dies"""
        self.game_ending = True

    def _update_ending(self, dt):
        """Update ending sequence"""
        # Animate texts
        if not self.final_text.started:
            self.final_text.started = True
            self.final_text.start_time = self.elapsed_time
            if self.sans_talking_sound:
                self.sans_talking_sound.play()
                duration = max(self.sans_talking_sound.get_length(), 3.0)  # Min 3s
                self.final_text.finish_time = self.elapsed_time + duration

        if self.final_text.update(self.elapsed_time) and not self.final_text2.started:
            self.final_text2.started = True
            self.final_text2.start_time = self.elapsed_time
            if self.sans_talking_sound:
                duration = max(self.sans_talking_sound.get_length(), 3.0)  # Min 3s - full audio duration
                self.final_text2.finish_time = self.elapsed_time + duration
                self.sans_talking_sound.play()

        self.final_text2.update(self.elapsed_time)

        # Start darkening after final text2
        if self.final_text2.started and self.elapsed_time >= self.final_text2.finish_time + self.final_darkening_delay:
            if self.end_darkening_progress == 0.0:
                pygame.mixer.music.stop()
                if self.flowey_laugh_sound:
                    self.flowey_laugh_sound.play()

            self.end_darkening_progress = min(self.end_darkening_progress + dt / DARKENING_DURATION, 1.0)
            if self.end_darkening_progress >= 1.0 and not pygame.mixer.get_busy():
                self.running = False

        self._update_flowey_animation(dt)

    def render(self):
        """Render frame"""
        game_over = self.game_over_image if self.show_game_over else None
        # Only show but_it_refused while game over is visible
        but_refused = None
        if self.but_it_refused.started and self.show_game_over:
            but_refused = self.but_it_refused.get_displayed()
        
        # Show final_text only during its animation, with delay before final_text2 appears
        final1 = None
        if self.final_text.started and not self.final_text2.started:
            final1 = self.final_text.get_displayed()
        
        # Show final_text2 with a slight delay after it starts
        final2 = None
        if self.final_text2.started:
            # Add 0.5s delay before final_text2 appears (fade transition)
            if self.elapsed_time - self.final_text2.start_time >= 0.5:
                final2 = self.final_text2.get_displayed()

        self.renderer.render_frame(
            background=self.bg, button_rect=self.play_button, button_exploded=self.button_exploded,
            particles=self.particles, flowey_frames=self.flowey_frames, flowey_frame_index=self.flowey_frame_index,
            flowey_pos=self.flowey_pos, mice=self.mice, phase1_sprites=self.phase1_sprites,
            phase2_sprites=self.phase2_sprites, score=self.score, flowey_visible=self.button_exploded,
            darkening_progress=self.end_darkening_progress, screen_shake_offset=self.screen_shake_offset,
            heart_full=self.heart_full if self.button_exploded else None, flowey_health=max(self.flowey_health, 0),
            game_over_image=game_over, but_it_refused_text=but_refused, final_text=final1, final_text2=final2
        )

    def run(self):
        """Main game loop"""
        self.final_darkening_delay = 2.0
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)


if __name__ == '__main__':
    Game().run()
