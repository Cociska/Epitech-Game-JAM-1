#!/usr/bin/env python3

import pygame
from sys import exit
from os import environ
from random import randint
from turtle import screensize
from screeninfo import get_monitors

pygame.init()
if randint(1, 10) == 5:
    screen_size = screensize()
    x = randint(0, screen_size[0])
    y = randint(0, screen_size[1])
else:
    monitor = get_monitors()[0]
    x = randint(0, monitor.width - 590)
    y = randint(0, monitor.height - 787)
environ['SDL_VIDEO_WINDOW_POS'] = "%d,%d" % (x,y)
WIDTH, HEIGHT = 590, 787
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("panar")
clock = pygame.time.Clock()
image = pygame.image.load("games/panar/panar.webp").convert_alpha()
orig_width, orig_height = image.get_size()
scale = 1.0
zoom_speed = 0.002

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    scale += zoom_speed
    new_width = int(orig_width * scale)
    new_height = int(orig_height * scale)
    zoomed_image = pygame.transform.smoothscale(image, (new_width, new_height))
    x = (WIDTH - new_width) // 2
    y = (HEIGHT - new_height) // 2
    screen.fill((0, 0, 0))
    screen.blit(zoomed_image, (x, y))
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
exit()
