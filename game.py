#!/usr/bin/env python3

from tkinter import *
from math import asin
from math import pi
from math import sqrt
import time
from random import randint
import sys
import pygame
from tkinter import *
from random import randint, choice
import pygame
import games.library.screen_glitchs
import time


class FPSCounter:
    def __init__(self, canvas):
        self.canvas = canvas
        self.last_time = time.time()
        self.fps_text = self.canvas.create_text(
            10, 10, anchor="nw", text="FPS: 0", fill="white", font=("Arial", 14)
        )

    def update(self):
        current_time = time.time()
        delta = current_time - self.last_time
        self.last_time = current_time
        if delta > 0:
            fps = int(1 / delta)
            self.canvas.itemconfig(self.fps_text, text=f"FPS: {fps}")

#####################################################################

#                             WINDOW

#####################################################################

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
images = {}
images['background'] = PhotoImage(file="games/pong/pong.png")
background.create_image(0, 0, anchor=NW, image=images['background'])

#####################################################################

#                           POSITIONS

#####################################################################
b_width = 25
b_height = 25
width = 20
height = 100
coords1 = [15, 400]
coords2 = [785 - width, 400]
coords_b = [400, 375]

#####################################################################

#                      SPRITE P1, P2 AND BALL

#####################################################################

joueur1 = background.create_rectangle(coords1[0], coords1[1], coords1[0] + width, coords1[1] + height, fill="white")
joueur2 = background.create_rectangle(coords2[0], coords2[1], coords2[0] + width, coords2[1] + height, fill="white")
ball = background.create_oval(coords_b[0], coords_b[1], coords_b[0] + b_width, coords_b[1] + b_height, fill="white")
score_J1 = 0
score_J2 = 0
txt_score1 = background.create_text(194, 188, text = score_J1, font="LiberationSansNarrow 30", fill="white")
txt_score2 = background.create_text(580, 188, text = score_J2, font="LiberationSansNarrow 30", fill="white")
background.pack()
fps_counter = FPSCounter(background)
vitesse_hz = 3
vitesse_vt = 0

######################################################################

# BOT SYSTEM

######################################################################

def manage_bot(coords):
    tolerance = height / 4 
    bot_center = coords[1] + height / 2
    ball_center = coords_b[1]
    if ball_center < bot_center - tolerance and coords[1] > 0:
        coords[1] -= 5
    elif ball_center > bot_center + tolerance and coords[1] < 800 - height:
        coords[1] += 5



#####################################################################

#                        CONTROLS STATE

#####################################################################

move_j1 = {'up': False, 'down': False}
move_j2 = {'up': False, 'down': False}

#####################################################################

#                         POSITIONS UPDATE

#####################################################################

def update_p_positions():
    if move_j1['up'] and coords1[1] > 0:
        coords1[1] -= 15
    if move_j1['down'] and coords1[1] < 800 - height:
        coords1[1] += 15
    manage_bot(coords2)
    background.coords(joueur1, coords1[0], coords1[1], coords1[0] + width, coords1[1] + height)
    background.coords(joueur2, coords2[0], coords2[1], coords2[0] + width, coords2[1] + height)
    window.after(10, update_p_positions)

def on_mouse_move(event):
    y = event.y - height/2
    coords1[1] = max(0, min(800 - height, y))

background.bind("<Motion>", on_mouse_move)

#####################################################################

#                           SCORING

######################################################################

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


######################################################################

#                         BALL SPEED

#######################################################################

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

######################################################################

#                       BALL MOVEMENT

######################################################################

def update_ball_positions():
    global coords1, coords2, coords_b, vitesse_hz, vitesse_vt, score_J1, score_J2, b_width, b_height
    coords_b[0] += vitesse_hz
    coords_b[1] += vitesse_vt
    # Collision avec le mur haut ou bas
    if coords_b[1] <= 0 or coords_b[1] >= 800 - b_height:
        vitesse_vt *= -1
        wall.play()
        if vitesse_hz <= 24.75:
            vitesse_hz += 0.25

    # Collision avec la raquette de gauche (J1)
    if (coords1[0] <= coords_b[0] <= coords1[0] + width) and (coords1[1] - 15 <= coords_b[1] <= coords1[1] + height):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
        if -25 < vitesse_vt <= 25:
            vitesse_vt += 1
            a = randint(1, 3)
            if a == 1:
                vitesse_vt *= -1
            elif randint(1, 13) == 5:
                vitesse_vt = 0
                vitesse_hz += 3

    # Collision avec la raquette de droite (J2)
    if (coords2[0] <= coords_b[0] + b_width <= coords2[0] + width) and (coords2[1] <= coords_b[1] + b_height <= coords2[1] + height + 15):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
        if -25 < vitesse_vt <= 25:
            vitesse_vt += 1
            a = randint(1, 3)
            if a == 1:
                vitesse_vt *= -1
            elif randint(1, 10) == 5:
                vitesse_vt = 0

    # But pour le joueur 1
    if coords_b[0] >= 800 - b_width:
        score_J1 += 1
        coords_b = [387, 375]
        vitesse_vt = 0
        vitesse_hz = -3 if vitesse_hz < 0 else 3
    # But pour le joueur 2
    elif coords_b[0] <= 0:
        score_J2 += 1
        coords_b = [387, 375]
        vitesse_vt = 0
        vitesse_hz = -3 if vitesse_hz < 0 else 3
    background.coords(ball, coords_b[0], coords_b[1], coords_b[0] + b_width, coords_b[1] + b_height)
    if score_J1 != 15 and score_J2 != 15:
        fps_counter.update()
        window.after(7, update_ball_positions)

def random_glitch():
    games.library.screen_glitchs.screen_glitch(800, 800, background, window)
    window.after(randint(500, 3000), random_glitch)



update_score()
update_p_positions()
update_ball_positions()
window.mainloop()
