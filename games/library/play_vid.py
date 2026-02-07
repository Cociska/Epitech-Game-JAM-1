import pygame
import random
import time
import os
from moviepy import VideoFileClip

def read_video():
    VIDEOS = [
        "games/vid/lob.mp4",
        "games/vid/china.mp4",
        "games/vid/penguin.mp4"
    ]
    video_path = random.choice(VIDEOS)
    pygame.init()
    pygame.mixer.init()
    clip = VideoFileClip(video_path)
    audio_path = "temp_audio.wav"
    clip.audio.write_audiofile(audio_path, logger=None)
    screen = pygame.display.set_mode(clip.size)
    pygame.display.set_caption("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")
    clock = pygame.time.Clock()
    pygame.mixer.music.load(audio_path)
    pygame.mixer.music.play()
    start_time = time.time()
    for frame in clip.iter_frames(fps=clip.fps, dtype="uint8"):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                clip.close()
                os.remove(audio_path)
                exit()
        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(surface, (0, 0))
        pygame.display.flip()
        clock.tick(clip.fps)
    pygame.mixer.music.stop()
    clip.close()
    pygame.quit()
    os.remove(audio_path)
