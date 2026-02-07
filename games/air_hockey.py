#!/usr/bin/env python3
import pygame
import math
from random import randint
import games.library.screen_glitchs as glitches_module

# Game constants
L, H = 800, 800
RAYON_PALET = 15
RAYON_MAILLET = 30
BUT_LARGEUR = 180
BLANC = (255, 255, 255)
ROUGE = (200, 50, 50)
VERT = (50, 200, 50)

# Global variables - will be initialized in game_loop
screen = None
game_surface = None
clock = None
font = None
big_font = None
img_joueur = None
img_ia = None
SCREEN_W = None
SCREEN_H = None

palet_pos = [L // 2, H // 2]
palet_vit = [0, 0]
score_joueur = 0
score_ia = 0
ia_pos = [L // 2, 80]
glitches = []
running = True
game_over = False

def get_scaled_pos(pos):
    scale = min(SCREEN_W / L, SCREEN_H / H)
    new_w, new_h = L * scale, H * scale
    offset_x = (SCREEN_W - new_w) / 2
    offset_y = (SCREEN_H - new_h) / 2
    x = (pos[0] - offset_x) / scale
    y = (pos[1] - offset_y) / scale
    return [x, y]

def random_vec():
    global palet_vit
    if randint(1, 500) == 1:
        palet_vit[0] = randint(-25, 25)
        palet_vit[1] = randint(-25, 25)

def _init_pygame():
    global screen, game_surface, clock, font, big_font, img_joueur, img_ia, SCREEN_W, SCREEN_H
    
    if screen is not None:  # Already initialized
        return
    
    pygame.init()
    
    info = pygame.display.Info()
    SCREEN_W, SCREEN_H = info.current_w, info.current_h
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
    
    game_surface = pygame.Surface((L, H))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 40)
    big_font = pygame.font.SysFont("Arial", 80)
    
    try:
        img_joueur = pygame.image.load("games/air_hockey/jeremy.jpg").convert_alpha()
        img_ia = pygame.image.load("games/air_hockey/paul.jpg").convert_alpha()
        img_joueur = pygame.transform.scale(img_joueur, (RAYON_MAILLET * 2, RAYON_MAILLET * 2))
        img_ia = pygame.transform.scale(img_ia, (RAYON_MAILLET * 2, RAYON_MAILLET * 2))
    except:
        img_joueur = pygame.Surface((RAYON_MAILLET*2, RAYON_MAILLET*2), pygame.SRCALPHA)
        pygame.draw.circle(img_joueur, VERT, (RAYON_MAILLET, RAYON_MAILLET), RAYON_MAILLET)
        img_ia = pygame.Surface((RAYON_MAILLET*2, RAYON_MAILLET*2), pygame.SRCALPHA)
        pygame.draw.circle(img_ia, ROUGE, (RAYON_MAILLET, RAYON_MAILLET), RAYON_MAILLET)

def game_loop():
    global palet_pos, palet_vit, score_joueur, score_ia, ia_pos, glitches, running, game_over, screen, game_surface, clock, font, big_font, img_joueur, img_ia, SCREEN_W, SCREEN_H
    
    _init_pygame()
    
    running = True
    game_over = False
    score_joueur = 0
    score_ia = 0
    palet_pos = [L // 2, H // 2]
    palet_vit = [0, 0]
    ia_pos = [L // 2, 80]
    glitches = []
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game_over and event.key == pygame.K_SPACE:
                    score_joueur, score_ia, game_over = 0, 0, False
                    palet_pos, palet_vit = [L//2, H//2], [0, 0]

        if not game_over:
            m_pos = pygame.mouse.get_pos()
            pos_souris = get_scaled_pos(m_pos)
            pos_souris[0] = max(RAYON_MAILLET, min(L - RAYON_MAILLET, pos_souris[0]))
            pos_souris[1] = max(H // 2 + RAYON_MAILLET, min(H - RAYON_MAILLET, pos_souris[1]))

            cible_x, cible_y = L // 2, 80
            if palet_pos[1] < H // 2:
                cible_x, cible_y = palet_pos[0], palet_pos[1]

            ia_pos[0] += (cible_x - ia_pos[0]) * 0.05
            ia_pos[1] += (cible_y - ia_pos[1]) * 0.05
            ia_pos[0] = max(RAYON_MAILLET, min(L - RAYON_MAILLET, ia_pos[0]))
            ia_pos[1] = max(RAYON_MAILLET, min(H // 2 - RAYON_MAILLET, ia_pos[1]))

            palet_pos[0] += palet_vit[0]
            palet_pos[1] += palet_vit[1]
            palet_vit[0] *= 0.99
            palet_vit[1] *= 0.99

            if palet_pos[0] < 0 or palet_pos[0] > L or palet_pos[1] < 0 or palet_pos[1] > H:
                if (L - BUT_LARGEUR) // 2 < palet_pos[0] < (L + BUT_LARGEUR) // 2:
                    if palet_pos[1] < 0: score_joueur += 1
                    else: score_ia += 1
                palet_pos, palet_vit = [L//2, H//2], [0, 0]

            if palet_pos[0] <= RAYON_PALET:
                palet_pos[0], palet_vit[0] = RAYON_PALET, palet_vit[0] * -1
            elif palet_pos[0] >= L - RAYON_PALET:
                palet_pos[0], palet_vit[0] = L - RAYON_PALET, palet_vit[0] * -1
            
            if (palet_pos[0] < (L - BUT_LARGEUR) // 2 or palet_pos[0] > (L + BUT_LARGEUR) // 2):
                if palet_pos[1] <= RAYON_PALET:
                    palet_pos[1], palet_vit[1] = RAYON_PALET, palet_vit[1] * -1
                elif palet_pos[1] >= H - RAYON_PALET:
                    palet_pos[1], palet_vit[1] = H - RAYON_PALET, palet_vit[1] * -1

            for m_p in [pos_souris, ia_pos]:
                dx, dy = palet_pos[0] - m_p[0], palet_pos[1] - m_p[1]
                dist = math.hypot(dx, dy)
                if dist < RAYON_PALET + RAYON_MAILLET:
                    angle = math.atan2(dy, dx)
                    palet_vit = [math.cos(angle) * 15, math.sin(angle) * 15]
                    palet_pos = [m_p[0] + (RAYON_PALET + RAYON_MAILLET + 1) * math.cos(angle),
                                 m_p[1] + (RAYON_PALET + RAYON_MAILLET + 1) * math.sin(angle)]

            if score_joueur >= 7 or score_ia >= 7: game_over = True

        game_surface.fill((0, 0, 0))
        if randint(0, 20) == 0:
            glitches_module.pgme_glitch(game_surface, L, H, glitches)

        now = pygame.time.get_ticks()
        for g in glitches[:]:
            if len(g) == 3:
                rect, color, end_time = g
                if now > end_time: glitches.remove(g)
                else: pygame.draw.rect(game_surface, color, rect)
            else:
                x1, y1, x2, y2, color, end_time = g
                if now > end_time: glitches.remove(g)
                else: pygame.draw.line(game_surface, color, (x1, y1), (x2, y2))

        pygame.draw.rect(game_surface, ROUGE, ((L-BUT_LARGEUR)//2, 0, BUT_LARGEUR, 5))
        pygame.draw.rect(game_surface, VERT, ((L-BUT_LARGEUR)//2, H-5, BUT_LARGEUR, 5))
        pygame.draw.line(game_surface, (80, 80, 80), (0, H//2), (L, H//2), 2)
        game_surface.blit(font.render(f"{score_ia}  -  {score_joueur}", True, (150, 150, 150)), (20, H // 2 - 20))

        if not game_over:
            pygame.draw.circle(game_surface, BLANC, (int(palet_pos[0]), int(palet_pos[1])), RAYON_PALET)
            game_surface.blit(img_ia, (int(ia_pos[0]) - RAYON_MAILLET, int(ia_pos[1]) - RAYON_MAILLET))
            game_surface.blit(img_joueur, (int(pos_souris[0]) - RAYON_MAILLET, int(pos_souris[1]) - RAYON_MAILLET))
        else:
            txt = big_font.render("GAGNE !" if score_joueur >= 7 else "PERDU...", True, VERT if score_joueur >= 7 else ROUGE)
            game_surface.blit(txt, (L//2 - txt.get_width()//2, H//2 - 100))
            retry = font.render("ESPACE POUR RECOMMENCER", True, BLANC)
            game_surface.blit(retry, (L//2 - retry.get_width()//2, H//2 + 20))

        screen.fill((20, 20, 20))
        scale = min(SCREEN_W / L, SCREEN_H / H)
        scaled_surface = pygame.transform.smoothscale(game_surface, (int(L * scale), int(H * scale)))
        screen.blit(scaled_surface, ((SCREEN_W - L * scale) // 2, (SCREEN_H - H * scale) // 2))
        
        pygame.display.flip()
        clock.tick(60)
        random_vec()
    
    pygame.quit()
    return score_joueur * 100