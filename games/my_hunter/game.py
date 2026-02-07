import random
import sys

import pygame

from games.my_hunter.audio import SoundGenerator, load_sound
from games.my_hunter.constants import (
    DARKENING_DURATION,
    DAMAGE_VOLUME,
    EXPLOSION_PARTICLES,
    EXPLOSION_START,
    FONT_BUTTON_SIZE,
    FONT_SCORE_SIZE,
    FPS,
    HITFLOWEY_VOLUME,
    LAUGH_VOLUME,
    MOUSE_PHASE1_COORDS,
    MOUSE_PHASE2_COORDS,
    MUSIC_DELAY,
    MUSIC_PATH,
    MUSIC_VOLUME,
    PLAY_BUTTON_HEIGHT,
    PLAY_BUTTON_WIDTH,
    ROUND2_MICE_COUNT,
    LoopKind,
    SQUEAK_VOLUME,
    SOUND_DAMAGE_PATH,
    SOUND_FLOWEY_HIT_PATH,
    SOUND_FLOWEY_LAUGH_PATH,
    SOUND_SANS_TALKING_PATH,
    SOUND_SQUEAK_PATH,
    SPRITE_BACKGROUND_PATH,
    SPRITE_COLORKEY,
    SPRITE_FLOWEY_PATH,
    SPRITE_GAMEOVER_PATH,
    SPRITE_HEARTS_PATH,
    SPRITE_MOUSE_SHEET_PATH,
    TITLE,
    TREMBLE_DURATION,
    TREMBLE_MAX_AMPLITUDE,
    TREMBLE_START,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from games.my_hunter.entities import Flowey, ParticleSystem
from games.my_hunter.managers import MouseManager, RoundManager
from games.my_hunter.renderer import Renderer
from games.my_hunter.text import AnimatedText


class Game:
    score = 0
    def __init__(self, loop_kind=LoopKind.FULL):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.elapsed_time = 0.0
        self.score = 0

        self.loop_kind = loop_kind
        self.exit_after_game_over = loop_kind == LoopKind.START
        self.allow_round2 = loop_kind in (LoopKind.END, LoopKind.FULL)
        self.music_enabled = loop_kind != LoopKind.END
        self.final_darkening_delay = 2.0

        self._init_ui()
        self._load_assets()
        self._load_sprites()
        self._init_game_state()
        self._apply_loop_overrides()

    def _init_ui(self):
        self.play_button = pygame.Rect(
            WINDOW_WIDTH // 2 - PLAY_BUTTON_WIDTH // 2,
            WINDOW_HEIGHT // 2 - PLAY_BUTTON_HEIGHT // 2,
            PLAY_BUTTON_WIDTH,
            PLAY_BUTTON_HEIGHT,
        )
        self.play_button_base = self.play_button.copy()
        self.fonts = {
            'button': pygame.font.Font(None, FONT_BUTTON_SIZE),
            'score': pygame.font.Font(None, FONT_SCORE_SIZE),
            'text': pygame.font.Font(None, 36),
        }
        self.renderer = Renderer(self.screen, self.fonts)
        self.particle_system = ParticleSystem()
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

        self.squeak_sound = load_sound(SOUND_SQUEAK_PATH, SQUEAK_VOLUME, SoundGenerator.create_squeak)
        self.damage_sound = load_sound(SOUND_DAMAGE_PATH, DAMAGE_VOLUME, SoundGenerator.create_damage)
        self.flowey_hit_sound = load_sound(SOUND_FLOWEY_HIT_PATH, HITFLOWEY_VOLUME)
        self.flowey_laugh_sound = load_sound(SOUND_FLOWEY_LAUGH_PATH, LAUGH_VOLUME)
        self.sans_talking_sound = load_sound(SOUND_SANS_TALKING_PATH, 1.0)

    def _load_sprites(self):
        sheet = pygame.image.load(SPRITE_MOUSE_SHEET_PATH)
        self.phase1_sprites = self._extract_sprites(sheet, MOUSE_PHASE1_COORDS)
        self.phase2_sprites = self._extract_sprites(sheet, MOUSE_PHASE2_COORDS)

        flowey_sheet = pygame.image.load(SPRITE_FLOWEY_PATH)
        self.flowey = Flowey(flowey_sheet)

    def _extract_sprites(self, sheet, coords):
        sprites = []
        for x1, y1, x2, y2 in coords:
            sprite = sheet.subsurface(pygame.Rect(x1, y1, x2 - x1, y2 - y1)).copy()
            sprite.set_colorkey(SPRITE_COLORKEY)
            sprite = sprite.convert_alpha()
            sprite = pygame.transform.scale(sprite, (int((x2 - x1) * 0.3), int((y2 - y1) * 0.3)))
            sprites.append(sprite)
        return sprites

    def _init_game_state(self):
        self.music_started = False
        self.button_exploded = False
        
        self.mouse_manager = MouseManager()
        self.round_manager = RoundManager(self.sans_talking_sound, self.allow_round2)

        self.but_it_refused = AnimatedText("But it refused")
        self.final_text = AnimatedText("I didn't say my last word..")
        self.final_text2 = AnimatedText("Remember me..")

        self.game_ending = False
        self.end_darkening_progress = 0.0

    def _apply_loop_overrides(self):
        if self.loop_kind == LoopKind.END:
            self._prepare_end_segment()

    def _prepare_end_segment(self):
        self.button_exploded = True
        self.music_started = False
        self.music_enabled = False
        self.mouse_manager.mice_spawned = self.mouse_manager.mice_spawned or 13
        self.round_manager.round1_complete = True
        self.elapsed_time = 19.5
        self.round_manager.round1_complete_time = self.elapsed_time - 7.0
        self.round_manager.show_game_over = True
        self.round_manager.game_over_shown_time = self.elapsed_time - 2.0
        self.screen_shake_offset = (0, 0)
        pygame.mixer.music.stop()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def _handle_click(self, pos):
        if self.button_exploded and self.flowey.check_collision(pos) and not self.game_ending:
            if self.round_manager.current_round == 1:
                if self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            else:
                if (self.mouse_manager.count_visible() == 0 and
                    self.mouse_manager.mice_spawned >= ROUND2_MICE_COUNT):
                    if self.flowey.take_damage():
                        self._start_ending()
                    if self.flowey_hit_sound:
                        self.flowey_hit_sound.play()
                elif self.flowey_hit_sound:
                    self.flowey_hit_sound.play()
            return
        
        if self.mouse_manager.handle_click(pos):
            self.score += 1
            if self.squeak_sound:
                self.squeak_sound.play()

    def update(self, dt):
        self.elapsed_time += dt
        if self.game_ending:
            self._update_ending(dt)
        else:
            self._update_gameplay(dt)
        self._apply_exit_conditions()

    def _update_gameplay(self, dt):
        self._update_music()
        self._update_button_tremble()
        self.particle_system.update(dt)
        
        if self.mouse_manager.update(dt, self.elapsed_time, self.round_manager.current_round,
                                      self.round_manager.round1_complete,
                                      self.phase1_sprites, self.phase2_sprites):
            if self.damage_sound:
                self.damage_sound.play()
        
        self.mouse_manager.try_spawn(self.elapsed_time, self.round_manager.current_round,
                                      self.round_manager.round1_complete)
        
        if self.button_exploded:
            self.flowey.update(dt) if not (self.round_manager.show_game_over and not self.but_it_refused.started) else None
        
        if self.round_manager.update(self.elapsed_time, self.mouse_manager, self.but_it_refused):
            self.round_manager.start_round2(self.elapsed_time, self.mouse_manager)
            self.flowey.health = 3

    def _update_music(self):
        if self.music_enabled and self.elapsed_time >= MUSIC_DELAY and not self.music_started:
            pygame.mixer.music.play(-1)
            self.music_started = True

    def _update_button_tremble(self):
        if not self.music_started:
            return
        
        if TREMBLE_START <= self.elapsed_time < EXPLOSION_START:
            elapsed = self.elapsed_time - TREMBLE_START
            amp = (elapsed / TREMBLE_DURATION) * TREMBLE_MAX_AMPLITUDE
            offset = (random.randint(-int(amp), int(amp)), random.randint(-int(amp), int(amp)))
            self.play_button.topleft = (
                self.play_button_base.x + offset[0],
                self.play_button_base.y + offset[1],
            )
            self.screen_shake_offset = offset
        elif self.elapsed_time >= EXPLOSION_START and not self.button_exploded:
            self._trigger_explosion()
        else:
            self.screen_shake_offset = (0, 0)

    def _trigger_explosion(self):
        self.button_exploded = True
        self.particle_system.create_explosion(
            self.play_button_base.centerx,
            self.play_button_base.centery,
            EXPLOSION_PARTICLES
        )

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
        
        self.flowey.update(dt)

    def _apply_exit_conditions(self):
        if self.round_manager.should_exit(self.elapsed_time, self.exit_after_game_over):
            self.running = False
            pygame.mixer.music.stop()

    def render(self):
        game_over = self.game_over_image if self.round_manager.show_game_over else None
        but_refused = None
        if self.but_it_refused.started and self.round_manager.show_game_over:
            but_refused = self.but_it_refused.get_displayed()
        
        final1 = None
        if self.final_text.started and not self.final_text2.started:
            final1 = self.final_text.get_displayed()
        
        final2 = None
        if self.final_text2.started:
            if self.elapsed_time - self.final_text2.start_time >= 0.5:
                final2 = self.final_text2.get_displayed()
        
        self.renderer.render_frame(
            background=self.bg,
            button_rect=self.play_button,
            button_exploded=self.button_exploded,
            particles=self.particle_system.get_particles(),
            flowey_frames=self.flowey.frames,
            flowey_frame_index=self.flowey.frame_index,
            flowey_pos=self.flowey.pos,
            mice=self.mouse_manager.mice,
            phase1_sprites=self.phase1_sprites,
            phase2_sprites=self.phase2_sprites,
            score=self.score,
            flowey_visible=self.button_exploded,
            darkening_progress=self.end_darkening_progress,
            screen_shake_offset=self.screen_shake_offset,
            heart_full=self.heart_full if self.button_exploded else None,
            flowey_health=max(self.flowey.health, 0),
            game_over_image=game_over,
            but_it_refused_text=but_refused,
            final_text=final1,
            final_text2=final2,
        )

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        return Game.score * 10
