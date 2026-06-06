import pygame
import random
import os
from constants import *

def create_pixel_surface(width, height, color, pattern_type):
    """Creates a procedural surface if image assets are missing."""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    if pattern_type == "player":
        # Simple spaceship shape
        pygame.draw.polygon(surface, color, [
            (width // 2, 0), (0, height), (width, height)
        ])
        pygame.draw.rect(surface, CYAN, (width // 4, height // 2, width // 2, height // 4))
    elif pattern_type == "enemy1":
        # Crab-like alien
        pygame.draw.rect(surface, color, (4, 4, width - 8, height - 8), border_radius=4)
        pygame.draw.circle(surface, WHITE, (width // 4, height // 3), 3)
        pygame.draw.circle(surface, WHITE, (3 * width // 4, height // 3), 3)
    elif pattern_type == "enemy2":
        # Octopus-like
        pygame.draw.ellipse(surface, color, (2, 2, width - 4, height - 4))
        pygame.draw.circle(surface, BLACK, (width // 3, height // 2), 2)
        pygame.draw.circle(surface, BLACK, (2 * width // 3, height // 2), 2)
    elif pattern_type == "bullet":
        pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=2)
    
    return surface

class Entity(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color, pattern_type, filename=None):
        super().__init__()
        self.image = None
        
        # Try loading image from file first
        if filename:
            path = os.path.join(IMAGES_DIR, filename)
            if os.path.exists(path):
                try:
                    self.image = pygame.image.load(path).convert_alpha()
                    # Scale to requested size if needed
                    self.image = pygame.transform.scale(self.image, (width, height))
                except:
                    pass
        
        # Fallback to procedural generation
        if self.image is None:
            self.image = create_pixel_surface(width, height, color, pattern_type)
            
        self.rect = self.image.get_rect(center=(x, y))

class Bullet(Entity):
    def __init__(self, x, y, direction, color=WHITE):
        super().__init__(x, y, 4, 12, color, "bullet", "bullet.png")
        self.direction = direction # -1 for up, 1 for down
        self.speed = BULLET_SPEED

    def update(self):
        self.rect.y += self.direction * self.speed
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Player(Entity):
    def __init__(self):
        super().__init__(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50, 40, 30, GREEN, "player", "player.png")
        self.speed = PLAYER_SPEED
        self.last_shot = 0
        self.shoot_delay = 500 # ms
        self.shield_timer = 0 # frames of invincibility

    def update(self, keys):
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.left > 0:
            self.rect.x -= self.speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        
        if self.shield_timer > 0:
            self.shield_timer -= 1
            # Visual flickering for shield
            if self.shield_timer % 10 < 5:
                self.image.set_alpha(150)
            else:
                self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)

    def shoot(self, bullets_group):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            bullet = Bullet(self.rect.centerx, self.rect.top, -1, CYAN)
            bullets_group.add(bullet)
            self.last_shot = now
            return True
        return False

class Enemy(Entity):
    def __init__(self, x, y, level):
        # Scale speed with level (starts at 0.8 for Level 1)
        self.speed = 0.8 + (level - 1) * 0.4
        color = random.choice([RED, PURPLE, YELLOW])
        
        # Decide pattern and filename
        if random.random() > 0.5:
            pattern = "enemy1"
            filename = "alien1.png"
        else:
            pattern = "enemy2"
            filename = "alien2.png"
            
        super().__init__(x, y, 35, 25, color, pattern, filename)
        self.direction = 1
        self.x = float(self.rect.x)

    def update(self):
        self.x += self.speed * self.direction
        self.rect.x = int(self.x)

    def shoot(self, bullets_group):
        bullet = Bullet(self.rect.centerx, self.rect.bottom, 1, RED)
        bullets_group.add(bullet)

    def shift_down(self):
        self.rect.y += ENEMY_DROP
        self.direction *= -1
        self.x = float(self.rect.x)

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.color = color
        self.timer = 15 # frames
        self.particles = []
        for _ in range(8):
            self.particles.append({
                'pos': [20, 20],
                'vel': [random.uniform(-3, 3), random.uniform(-3, 3)],
                'size': random.randint(2, 5)
            })

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()
        else:
            self.image.fill((0, 0, 0, 0))
            for p in self.particles:
                p['pos'][0] += p['vel'][0]
                p['pos'][1] += p['vel'][1]
                pygame.draw.circle(self.image, self.color, (int(p['pos'][0]), int(p['pos'][1])), p['size'])

class Bunker(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.size = 15
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.health = 3

    def update(self):
        # Change color based on health to show damage
        if self.health == 2:
            self.image.fill(YELLOW)
        elif self.health == 1:
            self.image.fill(RED)
        
        if self.health <= 0:
            self.kill()

class MysteryShip(pygame.sprite.Sprite):
    def __init__(self, side):
        super().__init__()
        
        # Try loading image
        path = os.path.join(IMAGES_DIR, "ufo.png")
        if os.path.exists(path):
            self.image = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 20))
        else:
            self.image = pygame.Surface((50, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, RED, (0, 0, 50, 20))
            pygame.draw.ellipse(self.image, WHITE, (10, 5, 30, 10))
        
        if side == 'right':
            x = SCREEN_WIDTH + 50
            self.speed = -3
        else:
            x = -50
            self.speed = 3
            
        self.rect = self.image.get_rect(topleft=(x, 40))

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, type):
        super().__init__()
        self.type = type # 'speed', 'rapid', 'life', 'shield'
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        color = YELLOW if type == 'speed' else CYAN if type == 'rapid' else GREEN if type == 'shield' else RED
        pygame.draw.circle(self.image, color, (10, 10), 10)
        pygame.draw.circle(self.image, WHITE, (10, 10), 5)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 3

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Boss(Entity):
    def __init__(self, level):
        super().__init__(SCREEN_WIDTH // 2, 80, 100, 60, PURPLE, "enemy2")
        self.health = 5 + level
        self.max_health = self.health
        self.speed = 2
        self.direction = 1
        self.last_shot = 0
        self.shoot_delay = 1000 - (level * 50)

    def update(self):
        self.rect.x += self.speed * self.direction
        if self.rect.right >= SCREEN_WIDTH - 50 or self.rect.left <= 50:
            self.direction *= -1
            
    def shoot(self, bullets_group):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            # Boss fires 3 bullets
            for offset in [-20, 0, 20]:
                bullet = Bullet(self.rect.centerx + offset, self.rect.bottom, 1, RED)
                bullets_group.add(bullet)
            self.last_shot = now
