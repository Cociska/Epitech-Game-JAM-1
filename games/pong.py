#!/usr/bin/env python3

from tkinter import *
from math import asin
from math import pi
from math import sqrt
import time
from random import randint
import sys
import pygame
from PIL import Image
from turtle import screensize
from screeninfo import get_monitors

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

if randint(1, 10) == 5:
    screen_size = screensize()
    x = randint(0, screen_size[0])
    y = randint(0, screen_size[1])
else:
    monitor = get_monitors()[0]
    x = randint(0, monitor.width - 590)
    y = randint(0, monitor.height - 787)
pygame.mixer.init()
wall = pygame.mixer.Sound("games/pong/wall.ogg")
paddle = pygame.mixer.Sound("games/pong/paddle.ogg")
score = pygame.mixer.Sound("games/pong/score.ogg")
window = Tk()
window.title("PONG")
window.attributes('-fullscreen', True)
window.configure(bg="black")
window.geometry(f"800x800+{x}+{y}")
window.resizable(False, False)
#####################################################################

#                             PHOTOS

#####################################################################

pied_img = Image.open("games/pong/panard.png").resize((100, 100), Image.LANCZOS)
pied_img.save("games/pong/panard_resized.png")

pied_w2 = pied_img.resize((100, 100 * 2), Image.LANCZOS)
pied_w2.save("games/pong/panard_resized_w2.png")
pied = PhotoImage(file="games/pong/panard_resized_w2.png")
photo = PhotoImage(file="games/pong/pong.png")
background = Canvas(window, width = 800, height = 800)
window.configure(cursor="none")
background.create_image(0, 0, anchor = NW, image = photo)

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
use_image_j1 = (randint(1, 10) == 1)
use_image_j2 = (randint(1, 10) == 1)

if use_image_j1:
    cx1 = coords1[0] + width / 2
    cy1 = coords1[1] + height / 2
    joueur1 = background.create_image(cx1, cy1, anchor=CENTER, image=pied)
else:
    joueur1 = background.create_rectangle(coords1[0], coords1[1], coords1[0] + width, coords1[1] + height, fill="white")

if use_image_j2:
    cx2 = coords2[0] + width / 2
    cy2 = coords2[1] + height / 2
    joueur2 = background.create_image(cx2, cy2, anchor=CENTER, image=pied)
else:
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

#####################################################################

#                        CONTROLS STATE

#####################################################################

move_j1 = {'up': False, 'down': False}
move_j2 = {'up': False, 'down': False}

#####################################################################

#                         POSITIONS UPDATE

#####################################################################

def update_p_positions():
    if coords1[1] < 0:
        coords1[1] = 0
    if coords1[1] > 800 - height:
        coords1[1] = 800 - height

    if coords2[1] < 0:
        coords2[1] = 0
    if coords2[1] > 800 - height:
        coords2[1] = 800 - height

    if 'use_image_j1' in globals() and use_image_j1:
        background.coords(joueur1, coords1[0] + width / 2, coords1[1] + height / 2)
    else:
        background.coords(joueur1, coords1[0], coords1[1], coords1[0] + width, coords1[1] + height)

    if 'use_image_j2' in globals() and use_image_j2:
        background.coords(joueur2, coords2[0] + width / 2, coords2[1] + height / 2)
    else:
        background.coords(joueur2, coords2[0], coords2[1], coords2[0] + width, coords2[1] + height)
    window.after(10, update_p_positions)

#####################################################################

#                          KEYS STATE

######################################################################

def on_mouse_move(event):
    try:
        canvas_width = int(background['width'])
    except Exception:
        canvas_width = 800
    if event.x < canvas_width / 2:
        y = event.y - height / 2
        if y < 0:
            y = 0
        if y > 800 - height:
            y = 800 - height
        coords1[1] = y
    else:
        y = event.y - height / 2
        if y < 0:
            y = 0
        if y > 800 - height:
            y = 800 - height
        coords2[1] = y

######################################################################

#                        KEY BINDINGS

######################################################################

background.bind("<Motion>", on_mouse_move)

#####################################################################

#                           SCORING

######################################################################

def update_score():
    global score_J1, score_J2
    
    if score_J1 != 150 and score_J2 != 150:
        background.itemconfig(txt_score1, text=score_J1)
        background.itemconfig(txt_score2, text=score_J2)
    elif score_J1 >= 150:
        background.itemconfig(txt_score1, text = "VICTORY", fill = "green", font = "NotoSerifKhmer 30")
        background.itemconfig(txt_score2, text = "LOOSE", fill = "red", font = "NotoSerifKhmer 30")
        background.coords(ball, 250, 800, 250 + width, 800 + height)
        background.itemconfig(ball, fill = "black")
        window.after(3000, window.destroy)
    elif score_J2 >= 150:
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
        if (vitesse_hz <= -25):
            return (vitesse_hz - 0.25)
        else:
            return (vitesse_hz)
    elif (vitesse_hz > 0):
        if (vitesse_hz >= 25):
            return (vitesse_hz + 0.25)
        else:
            return (vitesse_hz)
    return vitesse_hz

######################################################################

#                       BALL MOVEMENT

######################################################################

def update_ball_positions():
    global coords1, coords2, coords_b, vitesse_hz, vitesse_vt, score_J1, score_J2, b_width, b_height, joueur1, joueur2, use_image_j1, use_image_j2
    coords_b[0] += vitesse_hz
    coords_b[1] += vitesse_vt

    if (randint(1, 1000) == 1):
        vitesse_hz *= -1
        vitesse_vt *= -1
    if coords_b[1] <= 0 or coords_b[1] >= 800 - b_height:
        vitesse_vt *= -1
        wall.play()
        if vitesse_hz <= 24.75:
            vitesse_hz += 0.25
    if (coords1[0] <= coords_b[0] <= coords1[0] + width) and (coords1[1] - 15 <= coords_b[1] <= coords1[1] + height):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
        if not use_image_j1 and randint(1, 10) == 1:
            use_image_j1 = True
            try:
                background.delete(joueur1)
            except Exception:
                pass
            cx1 = coords1[0] + width / 2
            cy1 = coords1[1] + height / 2
            joueur1 = background.create_image(cx1, cy1, anchor=CENTER, image=pied)
        if -25 < vitesse_vt <= 25:
            vitesse_vt += 1
            a = randint(1, 3)
            if a == 1:
                vitesse_vt *= -1
            elif randint(1, 13) == 5:
                vitesse_vt = 0
                vitesse_hz += 3
    if (coords2[0] <= coords_b[0] + b_width <= coords2[0] + width) and (coords2[1] <= coords_b[1] + b_height <= coords2[1] + height + 15):
        vitesse_hz *= -1
        vitesse_hz = change_speed(vitesse_hz)
        paddle.play()
        if not use_image_j2 and randint(1, 10) == 1:
            use_image_j2 = True
            try:
                background.delete(joueur2)
            except Exception:
                pass
            cx2 = coords2[0] + width / 2
            cy2 = coords2[1] + height / 2
            joueur2 = background.create_image(cx2, cy2, anchor=CENTER, image=pied)
        if -25 < vitesse_vt <= 25:
            vitesse_vt += 1
            a = randint(1, 3)
            if a == 1:
                vitesse_vt *= -1
            elif randint(1, 10) == 5:
                vitesse_vt = 0
    if coords_b[0] >= 800 - b_width:
        score_J1 += 1
        score.play()
        coords_b = [387, 375]
        vitesse_vt = 0
        vitesse_hz = -3 if vitesse_hz < 0 else 3
    elif coords_b[0] <= 0:
        score_J2 += 1
        score.play()
        coords_b = [387, 375]
        vitesse_vt = 0
        vitesse_hz = -3 if vitesse_hz < 0 else 3
    background.coords(ball, coords_b[0], coords_b[1], coords_b[0] + b_width, coords_b[1] + b_height)
    if score_J1 != 150 and score_J2 != 150:
        fps_counter.update()
        window.after(7, update_ball_positions)




update_score()
update_p_positions()
update_ball_positions()
window.mainloop()
