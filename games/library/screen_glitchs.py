import tkinter as tk
import random
import pygame
COLORS = [
    f"#{r:02X}{g:02X}{b:02X}"
    for r in range(256)
    for g in range(256)
    for b in range(256)
]

def screen_glitch(WIDTH, HEIGHT, canvas, root):
    bug_type = random.randint(0, 2)
    if bug_type == 0:
        x = random.randint(1, WIDTH)
        y = random.randint(1, HEIGHT)
        size = random.randint(1, 4)
        item = canvas.create_rectangle(
            x, y, x + size, y + size,
            fill=random.choice(COLORS),
            outline=""
        )
    elif bug_type == 1:
        y = random.randint(0, HEIGHT)
        item = canvas.create_line(
            random.randint(0, WIDTH - 40), y,
            random.randint(40, WIDTH), y,
            fill=random.choice(COLORS),
            width=1
        )
    else:
        canvas.configure(bg=random.choice(["#000000", "#050505"]))
        root.after(80, lambda: canvas.configure(bg="black"))
        item = None
        return
    if item:
        root.after(random.randint(40, 120), lambda: canvas.delete(item))
    root.after(random.randint(800, 4000), screen_glitch, WIDTH, HEIGHT, canvas, root)


def pgme_glitch(screen, width, height, glitches):
    bug_type = random.randint(0, 2)
    
    if bug_type == 0:
        x = random.randint(0, width)
        y = random.randint(0, height)
        size = random.randint(1, 4)
        rect = pygame.Rect(x, y, size, size)
        color = random.choice(COLORS)
        glitches.append((rect, color, pygame.time.get_ticks() + random.randint(40, 120)))
    
    elif bug_type == 1:
        y = random.randint(0, height)
        x1 = random.randint(0, width - 40)
        x2 = random.randint(x1 + 1, min(x1 + 40, width))
        color = random.choice(COLORS)
        line = (x1, y, x2, y, color, pygame.time.get_ticks() + random.randint(40, 120))
        glitches.append(line)
    
    else:
        flash_color = random.choice([(0, 0, 0), (5, 5, 5)])
        screen.fill(flash_color)
        pygame.display.flip()