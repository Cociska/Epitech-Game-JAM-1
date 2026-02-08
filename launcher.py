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

def run_pong_loop(queue):
    from games.pong import game_loop
    result = game_loop()
    queue.put(result)

def run_basket_loop(queue):
    from games.basket import game_loop
    result = game_loop()
    queue.put(result)

def run_easy_hunter_loop(queue):
    from games.my_hunter.main import game_loop
    result = game_loop("start")
    queue.put(result)

def run_hard_hunter_loop(queue):
    from games.my_hunter.main import game_loop
    result = game_loop("end")
    queue.put(result)

def run_air_hokey_loop(queue):
    from games.air_hockey import game_loop
    result = game_loop()
    queue.put(result)

def main():
    last_game = None
    score = 0
    queue = multiprocessing.Queue()
    p = multiprocessing.Process(target=run_easy_hunter_loop, args=(queue,), name="game_loop")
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
    if not queue.empty():
        score += queue.get()
    g = [run_pong_loop, run_basket_loop, run_air_hokey_loop, run_hard_hunter_loop]
    for _ in range(4):
        sel = random.choice(g)
        g.remove(sel)

        # Use a Queue to communicate back from subprocess
        queue = multiprocessing.Queue()
        p = multiprocessing.Process(target=sel, args=(queue,), name="game_loop")
        p.start()
        
        duration = random.randint(45, 90)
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
    print("Memory access violation\n", os.getpid(), ": Segmentation fault (core failed to dumped)")

if __name__ == '__main__':
    main()
