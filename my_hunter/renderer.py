"""
Rendering Module
Handles all visual output to the screen
"""

import pygame
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FEATURE_COLOR, WHITE, BLACK,
    PLAY_BUTTON_WIDTH, PLAY_BUTTON_HEIGHT
)


class Renderer:
    """Manages all rendering operations"""

    def __init__(self, screen, fonts):
        """
        Initialize renderer with pygame screen and fonts
        
        Args:
            screen: pygame display surface
            fonts: dict with 'button' and 'score' font objects
        """
        self.screen = screen
        self.button_font = fonts['button']
        self.score_font = fonts['score']

    def render_background(self, background_surface, shake_offset):
        """
        Render background with optional screen shake
        
        Args:
            background_surface: The background image
            shake_offset: (x, y) offset for screen shake effect
        """
        self.screen.blit(background_surface, shake_offset)

    def render_button(self, button_rect):
        """
        Render the PLAY button
        
        Args:
            button_rect: pygame.Rect for button position
        """
        # Draw button background
        pygame.draw.rect(self.screen, FEATURE_COLOR, button_rect, border_radius=8)
        
        # Draw button text
        text = self.button_font.render("PLAY", True, WHITE)
        text_rect = text.get_rect(center=button_rect.center)
        self.screen.blit(text, text_rect)

    def render_particles(self, particles):
        """
        Render explosion particle effects
        
        Args:
            particles: list of particle dicts with 'x', 'y' keys
        """
        for p in particles:
            pygame.draw.circle(
                self.screen,
                FEATURE_COLOR,
                (int(p['x']), int(p['y'])),
                5  # particle radius
            )

    def render_flowey(self, flowey_frames, frame_index, flowey_pos):
        """
        Render Flowey character at current animation frame
        
        Args:
            flowey_frames: list of flowey sprite frames
            frame_index: current frame index
            flowey_pos: (x, y) position to draw at
        """
        if flowey_frames and frame_index < len(flowey_frames):
            self.screen.blit(flowey_frames[frame_index], flowey_pos)

    def render_mice(self, mice, phase1_sprites, phase2_sprites):
        """
        Render all active mice with appropriate rotation
        
        Args:
            mice: list of mouse dicts
            phase1_sprites: list of tilted entry sprites
            phase2_sprites: list of upright run sprites
        """
        for mouse in mice:
            # Skip invisible mice
            if not mouse['visible']:
                continue

            frame_idx = mouse['frame_index']
            mouse_x = int(mouse['pos'][0])
            mouse_y = int(mouse['pos'][1])

            # Phase 1: Tilted entry (rotated -80 degrees)
            if mouse['phase'] == 1:
                sprite = phase1_sprites[frame_idx]
                rotated = pygame.transform.rotate(sprite, -80)
                rect = rotated.get_rect(midbottom=(mouse_x, mouse_y))
                self.screen.blit(rotated, rect)

            # Phases 2-4: Upright running
            else:
                sprite = phase2_sprites[frame_idx]
                y_offset = sprite.get_height()
                self.screen.blit(sprite, (mouse_x, mouse_y - y_offset))

    def render_score(self, score, flowey_visible):
        """
        Render score counter in top-right corner
        Only shown when Flowey is visible
        
        Args:
            score: current score integer
            flowey_visible: boolean if Flowey is visible
        """
        if not flowey_visible:
            return

        # Render score text
        score_text = self.score_font.render(str(score), True, FEATURE_COLOR)
        
        # Position in top-right corner with padding
        text_rect = score_text.get_rect(topright=(WINDOW_WIDTH - 10, 10))
        self.screen.blit(score_text, text_rect)

    def render_darkening_overlay(self, darkening_progress):
        """
        Render progressive black fade overlay (0.0 = transparent, 1.0 = opaque)
        
        Args:
            darkening_progress: float from 0.0 to 1.0
        """
        # Create overlay surface
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Set alpha based on progress (0-255)
        alpha = int(darkening_progress * 255)
        overlay.set_alpha(alpha)
        
        # Fill with black
        overlay.fill(BLACK)
        
        # Blit to screen
        self.screen.blit(overlay, (0, 0))

    def render_frame(self, background, button_rect, button_exploded, particles, flowey_frames,
                     flowey_frame_index, flowey_pos, mice, phase1_sprites, phase2_sprites,
                     score, flowey_visible, darkening_progress, screen_shake_offset):
        """
        Render a complete frame with all game elements
        
        Args:
            background: background image surface
            button_rect: pygame.Rect of button
            button_exploded: boolean if button has exploded
            particles: list of particle effects
            flowey_frames: list of flowey sprites
            flowey_frame_index: current flowey frame
            flowey_pos: flowey position
            mice: list of mouse entities
            phase1_sprites: tilted mouse sprites
            phase2_sprites: upright mouse sprites
            score: current score
            flowey_visible: is flowey visible
            darkening_progress: fade to black progress
            screen_shake_offset: screen shake offset
        """
        # Background (with optional shake)
        self.render_background(background, screen_shake_offset)

        # Button (before explosion)
        if not button_exploded:
            self.render_button(button_rect)

        # Explosion particles
        self.render_particles(particles)

        # Flowey character (only if visible)
        if flowey_visible:
            self.render_flowey(flowey_frames, flowey_frame_index, flowey_pos)

        # Mice entities
        self.render_mice(mice, phase1_sprites, phase2_sprites)

        # Score display
        self.render_score(score, flowey_visible)

        # Ending darkening effect
        if darkening_progress > 0:
            self.render_darkening_overlay(darkening_progress)

        # Update display
        pygame.display.flip()
