import tkinter as tk
from random import randint, choice
import library.screen_glitchs
import pygame

root = tk.Tk()
root.geometry("590x787")
root.title("regarde sous ton lit avant de dormir")
root.configure(bg="black")
root.resizable(False, False)

# Sons
pygame.mixer.init()
attroupement = pygame.mixer.Sound("games/audio/Attroupement.mp3")
man = pygame.mixer.Sound("games/audio/man.mp3")
shipost = [attroupement, man]

# Images
image_files = [
    "games/qq/1.png",
    "games/qq/2.png",
    "games/qq/3.png",
    "games/qq/4.png",
    "games/qq/5.png"
]

images = [tk.PhotoImage(file=f) for f in image_files]

# Label pour le slideshow
label = tk.Label(root)
label.pack(expand=True)

# Références pour éviter le GC
label.image_refs = images
label.current_index = 0  # <- stocke l'index directement sur le label

Canvas = tk.Canvas(root, width=590, height=787)
def slideshow():
    # Mettre l'image courante
    label.config(image=images[label.current_index])
    label.image = images[label.current_index]  # garde la référence

    # Passer à l'image suivante
    label.current_index = (label.current_index + 1) % len(images)

    # Glitch
    library.screen_glitchs.screen_glitch(590, 787, Canvas, root)

    # Sons très rares
    if randint(1, 50000) < 10:
        choice(shipost).play()

    root.after(2000, slideshow)

slideshow()
root.mainloop()
