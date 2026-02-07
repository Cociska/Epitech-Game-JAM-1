import pygame

from games.my_hunter.constants import (
    BLACK,
    FEATURE_COLOR,
    PARTICLE_SIZE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    WHITE,
)


class Renderer:
    def __init__(self, screen, fonts):
        self.screen = screen
        self.button_font = fonts['button']
        self.score_font = fonts['score']
        self.text_font = fonts['text']

    def render_background(self, bg, shake):
        self.screen.blit(bg, shake)

    def render_button(self, rect):
        pygame.draw.rect(self.screen, FEATURE_COLOR, rect, border_radius=8)
        text = self.button_font.render("PLAY", True, WHITE)
        self.screen.blit(text, text.get_rect(center=rect.center))

    def render_particles(self, particles):
        for particle in particles:
            pygame.draw.circle(
                self.screen,
                FEATURE_COLOR,
                (int(particle['x']), int(particle['y'])),
                PARTICLE_SIZE,
            )

    def render_flowey(self, frames, idx, pos):
        if frames and idx < len(frames):
            self.screen.blit(frames[idx], pos)

    def render_mice(self, mice, phase1, phase2):
        for mouse in mice:
            if not mouse.visible:
                continue
            frame = phase1[mouse.frame_index] if mouse.phase == 1 else phase2[mouse.frame_index]
            x, y = int(mouse.pos[0]), int(mouse.pos[1])
            if mouse.phase == 1:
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

    def render_frame(
        self,
        background,
        button_rect,
        button_exploded,
        particles,
        flowey_frames,
        flowey_frame_index,
        flowey_pos,
        mice,
        phase1_sprites,
        phase2_sprites,
        score,
        flowey_visible,
        darkening_progress,
        screen_shake_offset,
        heart_full=None,
        flowey_health=0,
        game_over_image=None,
        but_it_refused_text=None,
        final_text=None,
        final_text2=None,
    ):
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
