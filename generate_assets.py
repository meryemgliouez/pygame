import pygame
import os
from constants import *
from sprites import create_pixel_surface

def generate_and_save_assets():
    pygame.init()
    # Create directories if they don't exist
    os.makedirs(IMAGES_DIR, exist_ok=True)
    
    # Assets to generate
    assets = [
        (40, 30, GREEN, "player", "player.png"),
        (35, 25, RED, "enemy1", "alien1.png"),
        (35, 25, PURPLE, "enemy2", "alien2.png"),
        (4, 12, CYAN, "bullet", "bullet.png"),
        (50, 20, RED, "ufo", "ufo.png") # Slightly custom for UFO
    ]
    
    for w, h, color, p_type, filename in assets:
        if p_type == "ufo":
            # Manual UFO surface since it's slightly different
            surface = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(surface, RED, (0, 0, w, h))
            pygame.draw.ellipse(surface, WHITE, (w//5, h//4, 3*w//5, h//2))
        else:
            surface = create_pixel_surface(w, h, color, p_type)
        
        path = os.path.join(IMAGES_DIR, filename)
        pygame.image.save(surface, path)
        print(f"Saved asset: {path}")

if __name__ == "__main__":
    generate_and_save_assets()
