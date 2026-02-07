import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*avx2.*")

import pygame
import sys
import math

WIDTH, HEIGHT = 800, 600
FPS = 120
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
ORANGE = (255, 100, 0)
GREY = (200, 200, 200)
BLUE = (0, 0, 255)

GRAVITY = 0.5
BOUNCE = 0.7
FRICTION = 0.995

class Hoop:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rim_radius = 40
        self.rim_thickness = 4
        self.backboard_width = 10
        self.backboard_height = 80
        self.rim_left = (self.x, self.y)
        self.rim_right = (self.x + self.rim_radius * 2, self.y)
        
    def draw(self, screen):
        pygame.draw.rect(screen, GREY, (self.x - self.backboard_width, self.y - self.backboard_height, self.backboard_width, self.backboard_height))
        
        pygame.draw.line(screen, RED, self.rim_left, self.rim_right, self.rim_thickness)
        pygame.draw.lines(screen, WHITE, False, [self.rim_left, (self.x + 10, self.y + 60), (self.x + self.rim_radius * 2 - 10, self.y + 60), self.rim_right], 2)

    def check_collision(self, ball):
        bb_rect = pygame.Rect(self.x - self.backboard_width, self.y - self.backboard_height, self.backboard_width, self.backboard_height)
        ball_rect = pygame.Rect(ball.x - ball.radius, ball.y - ball.radius, ball.radius * 2, ball.radius * 2)
        
        if bb_rect.colliderect(ball_rect):
            ball.dx *= -BOUNCE
            ball.x += ball.dx
        for point in [self.rim_left, self.rim_right]:
            dist = math.hypot(ball.x - point[0], ball.y - point[1])
            if dist < ball.radius + 2:
                nx = ball.x - point[0]
                ny = ball.y - point[1]
                length = math.hypot(nx, ny)
                if length == 0: continue
                nx /= length
                ny /= length
                dot = ball.dx * nx + ball.dy * ny
                ball.dx -= 2 * dot * nx * BOUNCE
                ball.dy -= 2 * dot * ny * BOUNCE
                ball.x = point[0] + nx * (ball.radius + 3)
                ball.y = point[1] + ny * (ball.radius + 3)

class Ball:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.dx = 0
        self.dy = 0
        self.dragging = False
    
    def update(self):
        if not self.dragging:
            self.dy += GRAVITY
            self.x += self.dx
            self.y += self.dy
            
            if self.y + self.radius > HEIGHT:
                self.y = HEIGHT - self.radius
                self.dy *= -BOUNCE
                self.dx *= FRICTION

                if abs(self.dy) < 1:
                    self.dy = 0
                if abs(self.dx) < 0.1:
                    self.dx = 0
            if self.x - self.radius < 0:
                self.x = self.radius
                self.dx *= -BOUNCE
            if self.x + self.radius > WIDTH:
                self.x = WIDTH - self.radius
                self.dx *= -BOUNCE
                
    def draw(self, screen):
        color = ORANGE if not self.dragging else (255, 140, 0)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 1)

OVERLAY_COLOR = (0, 0, 0, 0) 

class Game:
    def __init__(self):
        pygame.init()
        info = pygame.display.Info()
        self.screen_width = info.current_w
        self.screen_height = info.current_h

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.NOFRAME | pygame.SRCALPHA)
        pygame.display.set_caption("Basket brawl mais en mieux")
        self.clock = pygame.time.Clock()
        

        game_w, game_h = 800, 600
        game_x = (self.screen_width - game_w) // 2
        game_y = self.screen_height - game_h - 50
        self.game_rect = pygame.Rect(game_x, game_y, game_w, game_h)
        

        self.ball_start_pos = (self.game_rect.left + 150, self.game_rect.bottom - 100)
        self.ball = Ball(self.ball_start_pos[0], self.ball_start_pos[1], 20)
        

        self.hoop = Hoop(self.game_rect.left + 600, self.game_rect.top + 300)
        
        self.score = 0
        self.font = pygame.font.Font(None, 36)
        
        self.running = True

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                dist = math.hypot(mx - self.ball.x, my - self.ball.y)
                if dist < self.ball.radius * 3:
                    self.ball.dragging = True
                    self.ball.dx, self.ball.dy = 0, 0
            elif event.type == pygame.MOUSEBUTTONUP:
                if self.ball.dragging:
                    self.ball.dragging = False
                    mx, my = pygame.mouse.get_pos()
                    force = 0.15
                    self.ball.dx = (self.ball.x - mx) * force
                    self.ball.dy = (self.ball.y - my) * force
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.reset_ball()
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def reset_ball(self):
        self.ball.x, self.ball.y = self.ball_start_pos
        self.ball.dx, self.ball.dy = 0, 0

    def update(self):
        prev_ball_y = self.ball.y
        
        if not self.ball.dragging:
            self.ball.dy += GRAVITY
            self.ball.x += self.ball.dx
            self.ball.y += self.ball.dy
            

            if self.ball.y + self.ball.radius > self.game_rect.bottom:
                self.ball.y = self.game_rect.bottom - self.ball.radius
                self.ball.dy *= -BOUNCE
                self.ball.dx *= FRICTION
                if abs(self.ball.dy) < 1: self.ball.dy = 0
                if abs(self.ball.dx) < 0.1: self.ball.dx = 0


            

            if self.ball.x - self.ball.radius < 0:
                self.ball.x = self.ball.radius
                self.ball.dx *= -BOUNCE
            if self.ball.x + self.ball.radius > self.screen_width:
                self.ball.x = self.screen_width - self.ball.radius
                self.ball.dx *= -BOUNCE
                



        self.hoop.check_collision(self.ball)
            

        rim_y = self.hoop.y
        if (self.hoop.rim_left[0] < self.ball.x < self.hoop.rim_right[0]) and \
           (prev_ball_y < rim_y and self.ball.y >= rim_y):
               self.score += 1
               print(f"Score! Total: {self.score}")

    def draw(self):

        self.screen.fill(OVERLAY_COLOR)
        

        

        pygame.draw.rect(self.screen, WHITE, self.game_rect)

        pygame.draw.rect(self.screen, (222, 184, 135), (self.game_rect.left, self.game_rect.bottom - 20, self.game_rect.width, 20))

        pygame.draw.rect(self.screen, BLACK, self.game_rect, 2)
            
        self.hoop.draw(self.screen)
        self.ball.draw(self.screen)
            

        if self.ball.dragging:
             mx, my = pygame.mouse.get_pos()
             pygame.draw.line(self.screen, BLACK, (self.ball.x, self.ball.y), (mx, my), 1)
             

             pred_points = []
             vx = (self.ball.x - mx) * 0.15
             vy = (self.ball.y - my) * 0.15
             px, py = self.ball.x, self.ball.y
             for t in range(0, 30, 2):
                px = self.ball.x + vx * t
                py = self.ball.y + vy * t + 0.5 * GRAVITY * t * t
                pred_points.append((px, py))
             if len(pred_points) > 1:
                pygame.draw.lines(self.screen, GREY, False, pred_points, 2)
        

        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (self.game_rect.left + 20, self.game_rect.top + 20))
        reset_text = self.font.render("Press R to Reset | ESC to Quit", True, GREY)
        self.screen.blit(reset_text, (self.game_rect.left + 20, self.game_rect.top + 60))

        pygame.display.flip()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
