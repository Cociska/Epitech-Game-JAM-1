#!/usr/bin/env python3

import tkinter as tk
from random import randint
from turtle import screensize
from screeninfo import get_monitors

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
root = tk.Tk()
root.title("QQ")
root.geometry(f"590x787+{x}+{y}")
root.configure(bg="black")
root.resizable(False, False)

#####################################################################

#                             PHOTOS

#####################################################################

image_files = [
    "games/qq/1.png",
    "games/qq/2.png",
    "games/qq/3.png",
    "games/qq/4.png",
    "games/qq/5.png"
]

images = [tk.PhotoImage(file=f) for f in image_files]

label = tk.Label(root)
label.pack(expand=True)

index = 0

def slideshow():
    global index
    label.config(image=images[index])
    index = (index + 1) % len(images)
    root.after(2000, slideshow)

slideshow()
root.mainloop()
