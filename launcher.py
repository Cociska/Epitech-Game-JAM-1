#!/usr/bin/env python3
"""Simple launcher to discover and run games in the `games/` folder or at repo root.

It lists candidate .py files and runs the selected one as a subprocess.
"""
import os
import subprocess
import sys
import random
import time
import games.library.play_vid

ROOT = os.path.dirname(__file__)
GAMES_DIR = os.path.join(ROOT, 'games')

def is_game_file(path):
    name = os.path.basename(path)
    if name.startswith('__'):
        return False
    if not name.endswith('.py'):
        return False
    return True

def detect_backend(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            head = ''.join([next(f) for _ in range(30)])
    except Exception:
        return 'unknown'
    if 'Tk()' in head or 'from tkinter' in head or 'import tkinter' in head:
        return 'tkinter'
    if 'import pygame' in head or 'from pygame' in head:
        return 'pygame'
    return 'unknown'

def find_games():
    candidates = []
    if os.path.isdir(GAMES_DIR):
        for fn in os.listdir(GAMES_DIR):
            path = os.path.join(GAMES_DIR, fn)
            if is_game_file(path):
                candidates.append(path)
    return candidates

def main():
    last_game = None
    g = find_games()
    if not g:
        print('No games found in', GAMES_DIR)
        return
    try:
        for _ in range(10):
            sel = random.choice(g)
            while sel == last_game:
                sel = random.choice(g)
            backend = detect_backend(sel)
            duration = random.randint(45, 90) 
            p = subprocess.Popen([sys.executable, sel])
            try:
                ret = p.wait(timeout=duration)
                break
            except subprocess.TimeoutExpired:

                try:
                    p.terminate()
                except Exception:
                    pass
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:
                        p.kill()
                    except Exception:
                        pass
            time.sleep(1)
            last_game = sel
    except KeyboardInterrupt:
        print('', end='')
    games.library.play_vid.read_video()
    print('segfault noob\n')

if __name__ == '__main__':
    main()
