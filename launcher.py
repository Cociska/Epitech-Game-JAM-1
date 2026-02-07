#!/usr/bin/env python3
"""Simple launcher to discover and run games in the `games/` folder or at repo root.

It lists candidate .py files and runs the selected one as a subprocess.
"""
import os
import subprocess
import sys
import random
import time
import multiprocessing
multiprocessing.set_start_method('spawn', force=True)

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

def run_pong_loop(queue):
    from games.pong import game_loop
    result = game_loop()
    queue.put(result)

def run_basket_loop(queue):
    from games.basket import game_loop
    result = game_loop()
    queue.put(result)

def main():
    last_game = None
    score = 0
    g = [run_pong_loop, run_basket_loop]
    if not g:
        print('No games found in', GAMES_DIR)
        return
    for _ in range(4):
        sel = random.choice(g)
        g.remove(sel)

        # Use a Queue to communicate back from subprocess
        queue = multiprocessing.Queue()
        p = multiprocessing.Process(target=sel, args=(queue,), name="game_loop")
        p.start()
        
        duration = random.randint(45, 90) - score / 300
        elapsed = 0
        while p.is_alive():
            time.sleep(1)
            elapsed += 1
            if elapsed == duration:
                break

        if p.is_alive():
            p.terminate()
            p.join()
        # Get the result from the queue
        if not queue.empty():
            score += queue.get()
        
    print(f'End score: {score}')

if __name__ == '__main__':
    main()
