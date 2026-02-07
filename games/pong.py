#!/usr/bin/env python3
from tkinter import *
from random import randint, choice
import pygame
import library.screen_glitchs
import time

# ---------------------------------------------------
# INITIALISATION
# ---------------------------------------------------

pygame.mixer.init()
wall = pygame.mixer.Sound("games/pong/wall.ogg")
paddle = pygame.mixer.Sound("games/pong/paddle.ogg")
score_snd = pygame.mixer.Sound("games/pong/score.ogg")
window = Tk()
window.title("PONG")
window.attributes('-fullscreen', True)
window.configure(bg="black")
window.geometry("800x800")
window.resizable(False, False)
background = Canvas(window, width=800, height=800)
background.pack()
window.configure(cursor="none")

# ---------------------------------------------------
# IMAGES PERSISTANTES
# ---------------------------------------------------

images = {}
images['background'] = PhotoImage(file="games/pong/pong.png")

background.create_image(0, 0, anchor=NW, image=images['background'])

# ---------------------------------------------------
# POSITIONS
# ---------------------------------------------------

b_width = 25
b_height = 25
width = 20
height = 100

coords1 = [15, 400]
coords2 = [765, 400]
coords_b = [400, 375]

vitesse_hz = 3
vitesse_vt = 0

score_J1 = 0
score_J2 = 0

# ---------------------------------------------------
# JOUEURS
# ---------------------------------------------------

use_image_j1 = (randint(1, 10) == 1)
use_image_j2 = (randint(1, 10) == 1)


joueur1 = background.create_rectangle(coords1[0], coords1[1],
                                          coords1[0]+width, coords1[1]+height, fill="white")

joueur2 = background.create_rectangle(coords2[0], coords2[1],
                                          coords2[0]+width, coords2[1]+height, fill="white")

ball = background.create_oval(coords_b[0], coords_b[1],
                              coords_b[0]+b_width, coords_b[1]+b_height, fill="white")

txt_score1 = background.create_text(194, 188, text=score_J1, font="LiberationSansNarrow 30", fill="white")
txt_score2 = background.create_text(580, 188, text=score_J2, font="LiberationSansNarrow 30", fill="white")

# ---------------------------------------------------
# MISE À JOUR POSITIONS JOUEURS
# ---------------------------------------------------

def update_p_positions():
    if use_image_j1:
        background.coords(joueur1, coords1[0]+width/2, coords1[1]+height/2)
    else:
        background.coords(joueur1, coords1[0], coords1[1], coords1[0]+width, coords1[1]+height)
    if use_image_j2:
        background.coords(joueur2, coords2[0]+width/2, coords2[1]+height/2)
    else:
        background.coords(joueur2, coords2[0], coords2[1], coords2[0]+width, coords2[1]+height)
    window.after(10, update_p_positions)

# ---------------------------------------------------
# MOUVEMENT SOURIS
# ---------------------------------------------------

def on_mouse_move(event):
    y = event.y - height/2
    if event.x < 400:
        coords1[1] = max(0, min(800 - height, y))
    else:
        coords2[1] = max(0, min(800 - height, y))

background.bind("<Motion>", on_mouse_move)

# ---------------------------------------------------
# MISE À JOUR SCORE
# ---------------------------------------------------

def update_score():
    global score_J1, score_J2
    if score_J1 != 15 and score_J2 != 15:
        background.itemconfig(txt_score1, text=score_J1)
        background.itemconfig(txt_score2, text=score_J2)
    elif score_J1 >= 15:
        background.itemconfig(txt_score1, text = "VICTORY", fill = "green", font = "NotoSerifKhmer 30")
        background.itemconfig(txt_score2, text = "LOOSE", fill = "red", font = "NotoSerifKhmer 30")
        background.coords(ball, 250, 800, 250 + width, 800 + height)
        background.itemconfig(ball, fill = "black")
        window.after(3000, window.destroy)
    elif score_J2 >= 15:
        background.itemconfig(txt_score1, text = "LOOSE", fill = "red", font = "NotoSerifKhmer 30")
        background.itemconfig(txt_score2, text = "VICTORY", fill = "green", font = "NotoSerifKhmer 30")
        background.coords(ball, 250, 800, 250 + width, 800 + height)
        background.itemconfig(ball, fill = "black")
        window.after(3000, window.destroy)
    window.after(1, update_score)

# ---------------------------------------------------
# VITESSE BALL
# ---------------------------------------------------

def change_speed(vitesse_hz):
    if (vitesse_hz < 0):
        if (vitesse_hz >= -15):
            return (vitesse_hz - 0.25)
        else:
            return (vitesse_hz)
    elif (vitesse_hz > 0):
        if (vitesse_hz <= 15):
            return (vitesse_hz + 0.25)
        else:
            return (vitesse_hz)

# ---------------------------------------------------
# BALL MOVEMENT
# ---------------------------------------------------

def update_ball_positions():
    global coords_b, vitesse_hz, vitesse_vt, score_J1, score_J2, use_image_j1, use_image_j2, joueur1, joueur2

    coords_b[0] += vitesse_hz
    coords_b[1] += vitesse_vt

    # Collision murs
    if coords_b[1] <= 0 or coords_b[1] >= 800 - b_height:
        vitesse_vt *= -1
        wall.play()
        if abs(vitesse_hz) <= 24.75:
            vitesse_hz += 0.25
    if (coords1[0] <= coords_b[0] <= coords1[0]+width) and (coords1[1]-15 <= coords_b[1] <= coords1[1]+height):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
    if (coords2[0] <= coords_b[0]+b_width <= coords2[0]+width) and (coords2[1] <= coords_b[1]+b_height <= coords2[1]+height+15):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
    if coords_b[0] >= 800 - b_width:
        score_J1 += 1
        score_snd.play()
        coords_b[0], coords_b[1] = 387, 375
        vitesse_hz = -3
        vitesse_vt = 0
    elif coords_b[0] <= 0:
        score_J2 += 1
        score_snd.play()
        coords_b[0], coords_b[1] = 387, 375
        vitesse_hz = 3
        vitesse_vt = 0

    background.coords(ball, coords_b[0], coords_b[1], coords_b[0]+b_width, coords_b[1]+b_height)
    window.after(7, update_ball_positions)

# ---------------------------------------------------
# SCREEN GLITCHS ET SONS RARES
# ---------------------------------------------------

def random_glitch():
    library.screen_glitchs.screen_glitch(800, 800, background, window)
    window.after(randint(500, 3000), random_glitch)

# ---------------------------------------------------
# LANCEMENT
# ---------------------------------------------------

update_p_positions()
update_score()
update_ball_positions()
random_glitch()
window.mainloop()
