import math
import random

import pygame

from games.my_hunter.constants import (
    FLOWEY_FRAME_DURATION,
    FLOWEY_FRAME_HEIGHT,
    FLOWEY_FRAME_SPACING,
    FLOWEY_FRAME_WIDTH,
    FLOWEY_FRAMES_COUNT,
    FLOWEY_SCALE,
    MOUSE_FRAME_DURATION,
    PARTICLE_LIFETIME,
    PARTICLE_SPEED_RANGE,
    PHASE_DURATIONS,
    PHASE1_ARC,
    PHASE1_X_END,
    PHASE2_X_RANGE,
    PHASE3_ARC_HEIGHT,
    PHASE3_X_RANGE,
    PHASE4_X_END,
    PHASE4_Y_OFFSET,
    SPRITE_COLORKEY,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


class Mouse:
    def __init__(self, speed_mult=1.0):
        self.phase = 1
        self.phase_timer = 0.0
        self.frame_index = 0
        self.frame_timer = 0.0
        self.pos = (0, 340)
        self.hitbox = None
        self.visible = True
        self.speed_mult = speed_mult

    def update(self, dt, phase1_sprites, phase2_sprites):
        if not self.visible:
            return False

        self.phase_timer += dt
        self.frame_timer += dt
        
        if self.frame_timer >= MOUSE_FRAME_DURATION:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % 3

        duration = PHASE_DURATIONS[self.phase - 1] / self.speed_mult
        progress = min(self.phase_timer / duration, 1.0)
        
        self._update_position(progress)
        
        if progress >= 1.0:
            if self.phase < 4:
                self.phase += 1
                self.phase_timer = 0
            else:
                self.visible = False
                return True
        
        if self.visible:
            self._update_hitbox(phase1_sprites, phase2_sprites)
        
        return False

    def _update_position(self, progress):
        if self.phase == 1:
            self.pos = (progress * PHASE1_X_END, 362 - progress * PHASE1_ARC)
        elif self.phase == 2:
            self.pos = (
                PHASE2_X_RANGE[0] + progress * (PHASE2_X_RANGE[1] - PHASE2_X_RANGE[0]),
                321,
            )
        elif self.phase == 3:
            arc = math.sin(progress * math.pi) * PHASE3_ARC_HEIGHT
            self.pos = (
                PHASE3_X_RANGE[0] + progress * (PHASE3_X_RANGE[1] - PHASE3_X_RANGE[0]),
                321 - arc,
            )
        else:
            self.pos = (731 + progress * (PHASE4_X_END - 731), 322 + progress * PHASE4_Y_OFFSET)

    def _update_hitbox(self, phase1_sprites, phase2_sprites):
        frame = phase1_sprites[self.frame_index] if self.phase == 1 else phase2_sprites[self.frame_index]
        
        if self.phase == 1:
            rotated = pygame.transform.rotate(frame, -80)
            self.hitbox = rotated.get_rect(midbottom=(int(self.pos[0]), int(self.pos[1])))
        else:
            self.hitbox = pygame.Rect(
                int(self.pos[0]),
                int(self.pos[1]) - frame.get_height(),
                frame.get_width(),
                frame.get_height(),
            )

    def check_collision(self, pos):
        return self.hitbox and self.hitbox.collidepoint(pos)


class Flowey:
    def __init__(self, flowey_sheet):
        self.frames = []
        self._load_frames(flowey_sheet)
        self.frame_index = 0
        self.frame_timer = 0.0
        self.health = 3
        
        fw = FLOWEY_FRAME_WIDTH * FLOWEY_SCALE
        fh = FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE
        self.pos = (WINDOW_WIDTH // 2 - fw // 2 + 14, WINDOW_HEIGHT // 2 - fh // 2 - 10)
        self.hitbox = pygame.Rect(self.pos[0], self.pos[1], fw, fh)

    def _load_frames(self, flowey_sheet):
        for i in range(FLOWEY_FRAMES_COUNT):
            x = 1 + i * (FLOWEY_FRAME_WIDTH + FLOWEY_FRAME_SPACING)
            y = 397
            frame = flowey_sheet.subsurface(
                pygame.Rect(x, y, FLOWEY_FRAME_WIDTH, FLOWEY_FRAME_HEIGHT)
            ).copy()
            frame.set_colorkey(SPRITE_COLORKEY)
            frame = pygame.transform.scale(
                frame,
                (FLOWEY_FRAME_WIDTH * FLOWEY_SCALE, FLOWEY_FRAME_HEIGHT * FLOWEY_SCALE),
            )
            self.frames.append(frame)

    def update(self, dt):
        self.frame_timer += dt
        if self.frame_timer >= FLOWEY_FRAME_DURATION:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % FLOWEY_FRAMES_COUNT

    def check_collision(self, pos):
        return self.hitbox.collidepoint(pos)

    def take_damage(self):
        self.health -= 1
        return self.health <= 0


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def create_explosion(self, center_x, center_y, count):
        for _ in range(count):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(*PARTICLE_SPEED_RANGE)
            self.particles.append({
                'x': center_x,
                'y': center_y,
                'vx': speed * math.cos(angle),
                'vy': speed * math.sin(angle),
                'lifetime': PARTICLE_LIFETIME,
            })

    def update(self, dt):
        for particle in self.particles[:]:
            particle['x'] += particle['vx'] * dt
            particle['y'] += particle['vy'] * dt
            particle['lifetime'] -= dt
            if particle['lifetime'] <= 0:
                self.particles.remove(particle)

    def get_particles(self):
        return self.particles
