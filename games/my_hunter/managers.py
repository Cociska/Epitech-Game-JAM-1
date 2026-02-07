import random

import pygame

from games.my_hunter.constants import (
    GAME_OVER_DELAY,
    GAME_OVER_DISPLAY,
    GAME_OVER_EXIT_DELAY,
    MICE_SPAWN_RANDOMNESS,
    MICE_START,
    MUSIC_ROUND2_PATH,
    MUSIC_VOLUME,
    ROUND1_MICE_COUNT,
    ROUND2_MICE_COUNT,
    ROUND2_SPEED_VARIATION,
    SANS_TALK_DELAY,
)
from games.my_hunter.entities import Mouse


class MouseManager:
    def __init__(self):
        self.mice = []
        self.mice_spawned = 0
        self.last_spawn_time = 0.0

    def reset(self):
        self.mice.clear()
        self.mice_spawned = 0
        self.last_spawn_time = 0.0

    def update(self, dt, elapsed_time, current_round, round1_complete, phase1_sprites, phase2_sprites):
        damage_taken = False
        
        for mouse in self.mice[:]:
            if mouse.update(dt, phase1_sprites, phase2_sprites):
                damage_taken = True
                self.mice.remove(mouse)
        
        return damage_taken

    def try_spawn(self, elapsed_time, current_round, round1_complete):
        if elapsed_time < MICE_START:
            return
        
        max_mice = ROUND1_MICE_COUNT if current_round == 1 else ROUND2_MICE_COUNT
        
        if self.mice_spawned >= max_mice:
            return
        
        if round1_complete and current_round == 1:
            return
        
        base_interval = 20.0 / max_mice
        interval = base_interval * random.uniform(*MICE_SPAWN_RANDOMNESS)
        
        if elapsed_time - self.last_spawn_time >= interval:
            speed_mult = random.uniform(*ROUND2_SPEED_VARIATION) if current_round == 2 else 1.0
            self.mice.append(Mouse(speed_mult))
            self.last_spawn_time = elapsed_time
            self.mice_spawned += 1

    def handle_click(self, pos):
        for mouse in self.mice[:]:
            if mouse.check_collision(pos):
                self.mice.remove(mouse)
                return True
        return False

    def count_visible(self):
        return sum(1 for mouse in self.mice if mouse.visible)

    def has_visible_mice(self):
        return any(mouse.visible for mouse in self.mice)


class RoundManager:
    def __init__(self, sans_talking_sound, allow_round2):
        self.current_round = 1
        self.round1_complete = False
        self.round1_complete_time = 0.0
        self.show_game_over = False
        self.game_over_shown_time = None
        self.sans_talking_sound = sans_talking_sound
        self.allow_round2 = allow_round2

    def update(self, elapsed_time, mouse_manager, but_it_refused):
        if self.current_round != 1:
            return False
        
        if not self.round1_complete:
            if mouse_manager.mice_spawned >= ROUND1_MICE_COUNT and not mouse_manager.has_visible_mice():
                self.round1_complete = True
                self.round1_complete_time = elapsed_time
                pygame.mixer.music.stop()
            return False
        
        time_since = elapsed_time - self.round1_complete_time
        
        if time_since >= GAME_OVER_DELAY and not self.show_game_over:
            self.show_game_over = True
            self.game_over_shown_time = elapsed_time
        
        if self.show_game_over and not but_it_refused.started:
            if time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY:
                but_it_refused.started = True
                but_it_refused.start_time = elapsed_time
                if self.sans_talking_sound:
                    self.sans_talking_sound.play()
                    but_it_refused.finish_time = elapsed_time + self.sans_talking_sound.get_length()
        
        if but_it_refused.started:
            done = but_it_refused.update(elapsed_time)
            if done and time_since >= GAME_OVER_DELAY + GAME_OVER_DISPLAY + SANS_TALK_DELAY:
                if self.allow_round2:
                    return True
        
        return False

    def start_round2(self, elapsed_time, mouse_manager):
        self.current_round = 2
        self.show_game_over = False
        mouse_manager.reset()
        mouse_manager.last_spawn_time = elapsed_time
        pygame.mixer.music.load(MUSIC_ROUND2_PATH)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(-1)

    def should_exit(self, elapsed_time, exit_after_game_over):
        if not exit_after_game_over or self.game_over_shown_time is None:
            return False
        return elapsed_time - self.game_over_shown_time >= GAME_OVER_EXIT_DELAY
