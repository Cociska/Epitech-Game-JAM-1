import sys
import random
import math
import array
import pygame
import library.screen_glitchs as glitches_module

glitches = []
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60
TITLE = "my_hunter - it's not a bug, it's a feature"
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
SANS_TALK_DELAY = 4.0
MUSIC_VOLUME = 0.5
SQUEAK_VOLUME = 0.25
DAMAGE_VOLUME = 0.4
HITFLOWEY_VOLUME = 0.5
MUSIC_PATH = "games/my_hunter/musics/Spear_of_Justice.mp3"
MUSIC_ROUND2_PATH = "games/my_hunter/musics/undertale-megalovania.mp3"
SOUND_SQUEAK_PATH = "games/my_hunter/sounds/sqek.mp3"
SOUND_DAMAGE_PATH = "games/my_hunter/sounds/undertale-damage-taken.mp3"
SOUND_FLOWEY_HIT_PATH = "games/my_hunter/sounds/floweyhitsound.mp3"
SOUND_FLOWEY_LAUGH_PATH = "games/my_hunter/sounds/laught.mp3"
SOUND_SANS_TALKING_PATH = "games/my_hunter/sounds/just-sans-talking.mp3"
SPRITE_BACKGROUND_PATH = "games/my_hunter/images/arakis_epitech.png"
SPRITE_MOUSE_SHEET_PATH = "games/my_hunter/images/mouse_sprite.png"
SPRITE_FLOWEY_PATH = "games/my_hunter/images/flower_undertale.png"
SPRITE_GAMEOVER_PATH = "games/my_hunter/images/game_over.png"
SPRITE_HEARTS_PATH = "games/my_hunter/images/flower_undertale.png"
MOUSE_PHASE1_COORDS = [(98, 1582, 193, 1782), (98, 1092, 193, 1305), (98, 598, 193, 787)]
MOUSE_PHASE2_COORDS = [(118, 1822, 348, 1916), (118, 1327, 345, 1417), (149, 816, 349, 917)]


pygame.mixer.init()
attroupement = pygame.mixer.Sound("games/audio/Attroupement.mp3")
man = pygame.mixer.Sound("games/audio/man.mp3")
shipost = [attroupement, man]

class Renderer:
    def __init__(self, screen, fonts):
        self.screen = screen
        self.button_font = fonts['button']
        self.score_font = fonts['score']
        self.text_font = fonts['text']
    def render_glitch(self, glitch_function):
        if glitch_function:
            glitch_function(self.screen)
    def render_background(self, bg, shake):
        self.screen.blit(bg, shake)
    def render_button(self, rect):
        pygame.draw.rect(self.screen, FEATURE_COLOR, rect, border_radius=8)
        text = self.button_font.render("PLAY", True, WHITE)
        self.screen.blit(text, text.get_rect(center=rect.center))
    def render_particles(self, particles):
        for p in particles:
            pygame.draw.circle(self.screen, FEATURE_COLOR, (int(p['x']), int(p['y'])), 5)
    def render_flowey(self, frames, idx, pos):
        if frames and idx < len(frames):
            self.screen.blit(frames[idx], pos)
    def render_mice(self, mice, phase1, phase2):
        for mouse in mice:
            if not mouse['visible']:
                continue
            frame = phase1[mouse['frame_index']] if mouse['phase'] == 1 else phase2[mouse['frame_index']]
            x, y = int(mouse['pos'][0]), int(mouse['pos'][1])
            if mouse['phase'] == 1:
                rotated = pygame.transform.rotate(frame, -80)
                self.screen.blit(rotated, rotated.get_rect(midbottom=(x, y)))
            else:
                self.screen.blit(frame, (x, y - frame.get_height()))
    def render_score(self, score, visible):
        if not visible:
            return
        text = self.score_font.render(str(score), True, FEATURE_COLOR)
        self.screen.blit(text, text.get_rect(topright=(WINDOW_WIDTH - 10, 10)))
    def render_hearts(self, heart_full, health):
        if heart_full and health > 0:
            for i in range(health):
                self.screen.blit(heart_full, (10 + i * (heart_full.get_width() + 10), 10))
    def render_darkening_overlay(self, progress):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(int(progress * 255))
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
    def render_game_over(self, img):
        if img:
            self.screen.blit(img, img.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))
    def render_text(self, text, pos):
        if not text:
            return
        surf = self.text_font.render(text, True, WHITE)
        x, y = pos[0] + 120, pos[1] - 20
        rect = surf.get_rect(topleft=(x, y))
        bg_rect = rect.inflate(10, 6)
        bg = pygame.Surface((bg_rect.width, bg_rect.height))
        bg.set_alpha(150)
        bg.fill(BLACK)
        self.screen.blit(bg, bg_rect.topleft)
        self.screen.blit(surf, (x, y))
    def render_frame(self, background, button_rect, button_exploded, particles, flowey_frames, flowey_frame_index, flowey_pos, mice, phase1_sprites, phase2_sprites, score, flowey_visible, darkening_progress, screen_shake_offset, heart_full=None, flowey_health=0, game_over_image=None, but_it_refused_text=None, final_text=None, final_text2=None):
        self.render_background(background, screen_shake_offset)
        if not button_exploded:
            self.render_button(button_rect)
        self.render_particles(particles)
        if flowey_visible:
            self.render_flowey(flowey_frames, flowey_frame_index, flowey_pos)
        self.render_mice(mice, phase1_sprites, phase2_sprites)
        self.render_score(score, flowey_visible)
        self.render_hearts(heart_full, flowey_health)
        if game_over_image:
            self.render_game_over(game_over_image)
        if darkening_progress > 0:
            self.render_darkening_overlay(darkening_progress)
        if but_it_refused_text:
            self.render_text(but_it_refused_text, flowey_pos)
        elif final_text:
            self.render_text(final_text, flowey_pos)
        elif final_text2:
            self.render_text(final_text2, flowey_pos)
        pygame.display.flip()

class SoundGenerator:
    @staticmethod
    def sine_wave(freq, duration, sample_rate=22050):
        samples = int(sample_rate * duration)
        return [int(32767 * 0.5 * math.sin(2 * math.pi * freq * i / sample_rate)) for i in range(samples)]
    @staticmethod
    def create_squeak():
        samples = SoundGenerator.sine_wave(800, 0.1)
        SoundGenerator.apply_fadeout(samples, 0.7)
        return SoundGenerator.make_sound(samples, SQUEAK_VOLUME)
    @staticmethod
    def create_damage():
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
        fade_start = int(fade_ratio * len(samples))
        for i in range(fade_start, len(samples)):
            fade = 1 - (i - fade_start) / (len(samples) - fade_start)
            samples[i] = int(samples[i] * fade)
    @staticmethod
    def make_sound(samples, volume):
        sound = pygame.sndarray.make_sound(array.array('h', samples))
        sound.set_volume(volume)
        return sound

class AnimatedText:
    def __init__(self, text):
        self.text = text
        self.started = False
        self.start_time = 0.0
        self.finish_time = 0.0
        self.displayed_length = 0
    def update(self, elapsed_time):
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
        return self.text[:self.displayed_length] if self.started else None

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.elapsed_time = 0.0
        self.score = 0
        self._init_ui()
        self._load_assets()
        self._load_sprites()
        self._init_game_state()
    def _init_ui(self):
        self.play_button = pygame.Rect(WINDOW_WIDTH // 2 - PLAY_BUTTON_WIDTH // 2, WINDOW_HEIGHT // 2 - PLAY_BUTTON_HEIGHT // 2, PLAY_BUTTON_WIDTH, PLAY_BUTTON_HEIGHT)
        self.play_button_base = self.play_button.copy()
        self.fonts = {'button': pygame.font.Font(None, FONT_BUTTON_SIZE), 'score': pygame.font.Font(None, FONT_SCORE_SIZE), 'text': pygame.font.Font(None, 36)}
        self.renderer = Renderer(self.screen, self.fonts)
        self.particles = []
        self.screen_shake_offset = (0, 0)
    def _load_assets(self):
        self.bg = pygame.image.load(SPRITE_BACKGROUND_PATH)
        self.bg = pygame.transform.scale(self.bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
        gameover_img = pygame.image.load(SPRITE_GAMEOVER_PATH)
        size = gameover_img.get_size()
        self.game_over_image = pygame.transform.scale(gameover_img, (size[0] * 5, size[1] * 5))
        hearts_sheet = pygame.image.load(SPRITE_HEARTS_PATH)
        heart = hearts_sheet.subsurface(pygame.Rect(18, 39, 18, 17)).copy().convert_alpha()
        for color in ((138, 90, 157), (255, 255, 255), (195, 134, 255)):
            pixels = pygame.PixelArray(heart)
            pixels.replace(color, (0, 0, 0, 0))
            del pixels
        self.heart_full = pygame.transform.scale(heart, (18 * 5, 17 * 5))
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        self.squeak_sound = self._load_sound(SOUND_SQUEAK_PATH, SQUEAK_VOLUME, SoundGenerator.create_squeak)
        self.damage_sound = self._load_sound(SOUND_DAMAGE_PATH, DAMAGE_VOLUME, SoundGenerator.create_damage)
        self.flowey_hit_sound = self._load_sound(SOUND_FLOWEY_HIT_PATH, HITFLOWEY_VOLUME)
        self.flowey_laugh_sound = self._load_sound(SOUND_FLOWEY_LAUGH_PATH, LAUGH_VOLUME)
        self.sans_talking_sound = self._load_sound(SOUND_SANS_TALKING_PATH, 1.0)
    def _load_sound(self, path, volume, fallback=None):
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(volume)
            return sound
        except:
            return fallback() if fallback else None
    def _load_sprites(self):
        sheet = pygame.image.load(SPRITE_MOUSE_SHEET_PATH)
        self.phase1_sprites = self._extract_sprites(sheet, MOUSE_PHASE1_COORDS)
        self.phase2_sprites = self._extract_sprites(sheet, MOUSE_PHASE2_COORDS)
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
        sprites = []
        for x1, y1, x2, y2 in coords:
            sprite = sheet.subsurface(pygame.Rect(x1, y1, x2 - x1, y2 - y1)).copy()
            sprite.set_colorkey(SPRITE_COLORKEY)
            sprite = sprite.convert_alpha()
            sprite = pygame.transform.scale(sprite, (int((x2-x1) * 0.3), int((y2-y1) * 0.3)))
            sprites.append(sprite)
        return sprites
    def _init_game_state(self):
        self.music_started = False
        self.button_exploded = False
        self.mice = []
        self.last_spawn_time = 0.0
        self.mice_spawned = 0
        self.current_round = 1
        self.round1_complete = False
        self.round1_complete_time = 0.0
        self.show_game_over = False
        self.flowey_health = 3
        self.but_it_refused = AnimatedText("But it refused")
        self.final_text = AnimatedText("I didn't say my last word..")
        self.final_text2 = AnimatedText("Remember me..")
        self.game_ending = False
        self.end_darkening_progress = 0.0
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)
    def _handle_click(self, pos):
        if self.button_exploded and self.flowey_hitbox.collidepoint(pos) and not self.game_ending:
            if self.current_round == 1:
                if self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            else:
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
        self.elapsed_time += dt
        if self.game_ending:
            self._update_ending(dt)
        else:
            self._update_gameplay(dt)
    def _update_gameplay(self, dt):
        if self.elapsed_time >= MUSIC_DELAY and not self.music_started:
            pygame.mixer.music.play(-1)
            self.music_started = True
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
        self._update_particles(dt)
        self._update_mice(dt)
        self._update_flowey_animation(dt)
        self._update_round_transition(dt)
        if self.button_exploded and random.randint(1, 100) < 5:
            glitches_module.pgme_glitch(screen=self.screen, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, glitches=glitches)
    def _trigger_explosion(self):
        self.button_exploded = True
        for _ in range(EXPLOSION_PARTICLES):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(*PARTICLE_SPEED_RANGE)
            self.particles.append({'x': self.play_button_base.centerx, 'y': self.play_button_base.centery, 'vx': speed * math.cos(angle), 'vy': speed * math.sin(angle), 'lifetime': PARTICLE_LIFETIME})
    def _update_particles(self, dt):
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['lifetime'] -= dt
            if p['lifetime'] <= 0:
                self.particles.remove(p)
    def _update_mice(self, dt):
        if self.elapsed_time >= MICE_START:
            max_mice = ROUND1_MICE_COUNT if self.current_round == 1 else ROUND2_MICE_COUNT
            if self.mice_spawned < max_mice and (not self.round1_complete or self.current_round == 2):
                base_interval = (20.0 / (ROUND1_MICE_COUNT if self.current_round == 1 else ROUND2_MICE_COUNT))
                interval = base_interval * random.uniform(*MICE_SPAWN_RANDOMNESS)
                if self.elapsed_time - self.last_spawn_time >= interval:
                    speed_mult = random.uniform(*ROUND2_SPEED_VARIATION) if self.current_round == 2 else 1.0
                    self.mice.append({'phase': 1, 'phase_timer': 0.0, 'frame_index': 0, 'frame_timer': 0.0, 'pos': (0, 340), 'hitbox': None, 'visible': True, 'speed_mult': speed_mult})
                    self.last_spawn_time = self.elapsed_time
                    self.mice_spawned += 1
        for mouse in self.mice:
            if not mouse['visible']:
                continue
            mouse['phase_timer'] += dt
            mouse['frame_timer'] += dt
            if mouse['frame_timer'] >= MOUSE_FRAME_DURATION:
                mouse['frame_timer'] = 0
                mouse['frame_index'] = (mouse['frame_index'] + 1) % 3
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
            if mouse['visible']:
                frame = self.phase1_sprites[mouse['frame_index']] if phase == 1 else self.phase2_sprites[mouse['frame_index']]
                if phase == 1:
                    rotated = pygame.transform.rotate(frame, -80)
                    mouse['hitbox'] = rotated.get_rect(midbottom=(int(mouse['pos'][0]), int(mouse['pos'][1])))
                else:
                    mouse['hitbox'] = pygame.Rect(int(mouse['pos'][0]), int(mouse['pos'][1]) - frame.get_height(), frame.get_width(), frame.get_height())
    def _update_flowey_animation(self, dt):
        if not self.button_exploded:
            return
        if self.show_game_over and not self.but_it_refused.started:
            return
        self.flowey_frame_timer += dt
        if self.flowey_frame_timer >= FLOWEY_FRAME_DURATION:
            self.flowey_frame_timer = 0
            self.flowey_frame_index = (self.flowey_frame_index + 1) % FLOWEY_FRAMES_COUNT
    def _update_round_transition(self, dt):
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
        if time_since >= GAME_OVER_DELAY and not self.show_game_over:
            self.show_game_over = True
        if self.show_game_over and not self.but_it_refused.started:
            if time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY:
                self.but_it_refused.started = True
                self.but_it_refused.start_time = self.elapsed_time
                if self.sans_talking_sound:
                    self.sans_talking_sound.play()
                    self.but_it_refused.finish_time = self.elapsed_time + self.sans_talking_sound.get_length()
        if self.but_it_refused.started:
            done = self.but_it_refused.update(self.elapsed_time)
            if done and time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY + SANS_TALK_DELAY:
                self._start_round2()
    def _start_round2(self):
        self.current_round = 2
        self.show_game_over = False
        self.mice_spawned = 0
        self.last_spawn_time = self.elapsed_time
        self.flowey_health = 3
        pygame.mixer.music.load(MUSIC_ROUND2_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(-1)
    def _start_ending(self):
        self.game_ending = True
    def _update_ending(self, dt):
        if not self.final_text.started:
            self.final_text.started = True
            self.final_text.start_time = self.elapsed_time
            if self.sans_talking_sound:
                self.sans_talking_sound.play()
                duration = max(self.sans_talking_sound.get_length(), 3.0)
                self.final_text.finish_time = self.elapsed_time + duration
        if self.final_text.update(self.elapsed_time) and not self.final_text2.started:
            self.final_text2.started = True
            self.final_text2.start_time = self.elapsed_time
            if self.sans_talking_sound:
                duration = max(self.sans_talking_sound.get_length(), 3.0)
                self.final_text2.finish_time = self.elapsed_time + duration
                self.sans_talking_sound.play()
        self.final_text2.update(self.elapsed_time)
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
        game_over = self.game_over_image if self.show_game_over else None
        but_refused = None
        if self.but_it_refused.started and self.show_game_over:
            but_refused = self.but_it_refused.get_displayed()
        final1 = None
        if self.final_text.started and not self.final_text2.started:
            final1 = self.final_text.get_displayed()
        final2 = None
        if self.final_text2.started:
            if self.elapsed_time - self.final_text2.start_time >= 0.5:
                final2 = self.final_text2.get_displayed()
        self.renderer.render_frame(background=self.bg, button_rect=self.play_button, button_exploded=self.button_exploded, particles=self.particles, flowey_frames=self.flowey_frames, flowey_frame_index=self.flowey_frame_index, flowey_pos=self.flowey_pos, mice=self.mice, phase1_sprites=self.phase1_sprites, phase2_sprites=self.phase2_sprites, score=self.score, flowey_visible=self.button_exploded, darkening_progress=self.end_darkening_progress, screen_shake_offset=self.screen_shake_offset, heart_full=self.heart_full if self.button_exploded else None, flowey_health=max(self.flowey_health, 0), game_over_image=game_over, but_it_refused_text=but_refused, final_text=final1, final_text2=final2)
        if self.button_exploded and random.randint(1, 100) < 5:
            glitches_module.pgme_glitch(screen=self.screen, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, glitches=glitches)
        pygame.display.flip()

    def run(self):
        self.final_darkening_delay = 2.0
        while self.running:
            if random.randint(1, 10000) < 10 and random.randint(1, 5) != 5:
                random.choice(shipost).play()
            elif random.randint(1, 10000) < 10:
                for _ in range(random.randint(2, 10)):
                    random.choice(shipost).play()
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)

if __name__ == '__main__':
    Game().run()
