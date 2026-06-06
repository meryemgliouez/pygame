import pygame
import os
import sys
import random
from constants import *
from sprites import Player, Enemy, Bullet, Explosion, Bunker, MysteryShip, PowerUp, Boss

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init() # For sounds
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Invaders - Galactic Defense")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Rendering surface for screen shake
        self.display_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Sounds
        self.sounds = {}
        self.load_sounds()
        
        # State: 'MENU', 'PLAYING', 'PAUSED', 'GAMEOVER'
        self.state = 'MENU'
        
        # Fonts
        self.font_large = pygame.font.SysFont(FONT_BOLD, 64)
        self.font_medium = pygame.font.SysFont(FONT_MAIN, 32)
        self.font_small = pygame.font.SysFont(FONT_MAIN, 20)
        
        # Game Data
        self.score = 0
        self.high_score = self.load_high_score()
        self.level = 1
        self.lives = MAX_LIVES
        
        # Sprite Groups
        self.player_group = pygame.sprite.GroupSingle()
        self.enemy_group = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.bunkers = pygame.sprite.Group()
        self.mystery_ship = pygame.sprite.GroupSingle()
        self.powerups = pygame.sprite.Group()
        
        # Starfield
        self.stars = []
        for _ in range(100):
            self.stars.append([random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.uniform(0.5, 3)])
        
        # Juice Effects
        self.shake_amount = 0
            
        self.reset_game()
        self.transition_timer = 0

    def reset_game(self):
        self.player_group.empty()
        self.enemy_group.empty()
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.explosions.empty()
        self.bunkers.empty()
        self.mystery_ship.empty()
        self.powerups.empty()
        
        self.player = Player()
        self.player_group.add(self.player)
        self.spawn_enemies()
        self.create_bunkers()
        
        if self.state == 'GAMEOVER':
            self.score = 0
            # level is NOT reset here to allow retrying the current level
            self.lives = MAX_LIVES

    def load_sounds(self):
        sound_files = {
            'shoot': 'shoot.wav',
            'explosion': 'explosion.wav',
            'game_over': 'game_over.wav'
        }
        for key, filename in sound_files.items():
            path = os.path.join(SOUNDS_DIR, filename)
            if os.path.exists(path):
                self.sounds[key] = pygame.mixer.Sound(path)
            else:
                self.sounds[key] = None

    def play_sound(self, key):
        if self.sounds.get(key):
            self.sounds[key].play()

    def spawn_enemies(self):
        # Boss every 5 levels
        if self.level % 5 == 0:
            self.enemy_group.add(Boss(self.level))
            return

        # Scale number of enemies with level
        # Level 1: 3 rows, 7 cols (21 enemies)
        # Level 2: 4 rows, 8 cols (32 enemies)
        rows = min(3 + (self.level - 1) // 2, 6)
        cols = min(7 + (self.level - 1), 11)
        
        # Calculate start position to center the grid
        grid_width = (cols - 1) * 60
        start_x = (SCREEN_WIDTH - grid_width) // 2
        
        for row in range(rows):
            for col in range(cols):
                enemy = Enemy(start_x + col * 60, 60 + row * 40, self.level)
                self.enemy_group.add(enemy)

    def create_bunkers(self):
        bunker_structure = [
            "  XXXXX  ",
            " XXXXXXX ",
            "XXXXXXXXX",
            "XXX   XXX",
            "XXX   XXX"
        ]
        num_bunkers = 4
        spacing = SCREEN_WIDTH // (num_bunkers + 1)
        
        for i in range(num_bunkers):
            start_x = spacing * (i + 1) - 40
            start_y = SCREEN_HEIGHT - 150
            for row_idx, row in enumerate(bunker_structure):
                for col_idx, char in enumerate(row):
                    if char == "X":
                        bunker_piece = Bunker(start_x + col_idx * 10, start_y + row_idx * 10)
                        self.bunkers.add(bunker_piece)

    def load_high_score(self):
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, "r") as f:
                try:
                    return int(f.read())
                except:
                    return 0
        return 0

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            with open(HIGH_SCORE_FILE, "w") as f:
                f.write(str(self.high_score))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.state == 'MENU':
                    if event.key == pygame.K_SPACE:
                        self.state = 'PLAYING'
                elif self.state == 'PLAYING':
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = 'PAUSED'
                    if event.key == pygame.K_SPACE:
                        if self.player.shoot(self.player_bullets):
                            self.play_sound('shoot')
                elif self.state == 'PAUSED':
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = 'PLAYING'
                elif self.state == 'GAMEOVER':
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                        self.state = 'PLAYING'
                    if event.key == pygame.K_q:
                        self.running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == 'MENU' or self.state == 'GAMEOVER':
                    if self.state == 'GAMEOVER':
                        self.reset_game()
                    self.state = 'PLAYING'

    def update(self):
        # Update animations and background regardless of state
        self.enemy_group.update()
        self.mystery_ship.update()
        self.explosions.update()
        self.bunkers.update()
        self.powerups.update()
        
        # Screen Shake decay
        if self.shake_amount > 0:
            self.shake_amount -= 1

        # Starfield movement
        for star in self.stars:
            star[1] += star[2] * 0.5 # speed
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, SCREEN_WIDTH)

        # Logic specific to PLAYING state
        if self.state == 'PLAYING':
            keys = pygame.key.get_pressed()
            self.player_group.update(keys)
            self.player_bullets.update()
            self.enemy_bullets.update()
            
            # Non-blocking Level Transition
            if len(self.enemy_group) == 0 and self.transition_timer == 0:
                self.transition_timer = 90 # ~1.5 seconds at 60 FPS
            
            if self.transition_timer > 0:
                self.transition_timer -= 1
                if self.transition_timer == 0:
                    self.level += 1
                    self.spawn_enemies()
                    self.player_bullets.empty()
                    self.enemy_bullets.empty()

        # Enemy movement logic (reversing at edges) - Always active
        edge_reached = False
        for enemy in self.enemy_group:
            if enemy.rect.right >= SCREEN_WIDTH or enemy.rect.left <= 0:
                edge_reached = True
                break
        
        if edge_reached:
            for enemy in self.enemy_group:
                enemy.shift_down()

        # Logic specific to PLAYING state (Collisions, Shooting)
        if self.state == 'PLAYING':
            keys = pygame.key.get_pressed()
            self.player_group.update(keys)
            self.player_bullets.update()
            self.enemy_bullets.update()
            
            # Enemy shooting frequency scales with level
            shoot_chance = min(1 + self.level * 0.5, 4)
            if len(self.enemy_group) > 0 and random.uniform(0, 100) < shoot_chance:
                shooter = random.choice(self.enemy_group.sprites())
                if isinstance(shooter, Boss):
                    shooter.shoot(self.enemy_bullets)
                else:
                    shooter.shoot(self.enemy_bullets)
            
            # Mystery Ship spawning
            if not self.mystery_ship and random.randint(0, 1000) < 5:
                side = random.choice(['left', 'right'])
                self.mystery_ship.add(MysteryShip(side))
            
            # Collisions: Enemy vs Player Bullets
            hits = pygame.sprite.groupcollide(self.enemy_group, self.player_bullets, False, True)
            for hit in hits:
                if isinstance(hit, Boss):
                    hit.health -= 1
                    self.shake_amount = 8
                    if hit.health <= 0:
                        hit.kill()
                        self.score += 500
                        self.play_sound('explosion')
                        self.explosions.add(Explosion(hit.rect.centerx, hit.rect.centery, PURPLE))
                        self.shake_amount = 20
                else:
                    hit.kill()
                    self.score += 10
                    self.play_sound('explosion')
                    self.explosions.add(Explosion(hit.rect.centerx, hit.rect.centery, hit.image.get_at((10,10))))
                    self.shake_amount = 5
                
                # Random PowerUp drop
                if random.random() < 0.1: # 10% chance
                    p_type = random.choice(['speed', 'rapid', 'life', 'shield'])
                    self.powerups.add(PowerUp(hit.rect.centerx, hit.rect.centery, p_type))
            
            # Collisions: Player bullets vs Mystery Ship
            if pygame.sprite.groupcollide(self.mystery_ship, self.player_bullets, True, True):
                self.score += 100
                self.play_sound('explosion')
                # Add a big explosion for the UFO
                for _ in range(5):
                    self.explosions.add(Explosion(
                        random.randint(self.screen.get_rect().centerx - 25, self.screen.get_rect().centerx + 25),
                        40, RED
                    ))
            
            # Collisions: Enemy bullets vs Player
            if pygame.sprite.spritecollide(self.player, self.enemy_bullets, True):
                self.handle_player_hit()
                self.shake_amount = 10

            # Collisions: Player vs PowerUps
            collected = pygame.sprite.spritecollide(self.player, self.powerups, True)
            for p in collected:
                self.apply_powerup(p.type)

            # Collisions: Bullets vs Bunkers
            # Player bullets hitting bunkers
            hits = pygame.sprite.groupcollide(self.bunkers, self.player_bullets, False, True)
            for bunker in hits:
                bunker.health -= 1
            
            # Enemy bullets hitting bunkers
            hits = pygame.sprite.groupcollide(self.bunkers, self.enemy_bullets, False, True)
            for bunker in hits:
                bunker.health -= 1

            # Enemies hitting bunkers
            pygame.sprite.groupcollide(self.bunkers, self.enemy_group, True, False)

            # Collisions: Enemies vs Player
            if pygame.sprite.spritecollide(self.player, self.enemy_group, False):
                self.handle_player_hit()

            # Enemies reaching bottom
            for enemy in self.enemy_group:
                if enemy.rect.bottom >= self.player.rect.top:
                    self.state = 'GAMEOVER'
                    self.play_sound('game_over')
                    self.save_high_score()

    def handle_player_hit(self):
        if self.player.shield_timer > 0:
            return # Invincible
            
        self.lives -= 1
        self.play_sound('explosion')
        self.explosions.add(Explosion(self.player.rect.centerx, self.player.rect.centery, GREEN))
        self.shake_amount = 15
        self.reset_positions()
        if self.lives <= 0:
            self.state = 'GAMEOVER'
            self.play_sound('game_over')
            self.save_high_score()

    def apply_powerup(self, type):
        if type == 'life':
            self.lives = min(self.lives + 1, 5)
        elif type == 'speed':
            self.player.speed += 1
        elif type == 'rapid':
            self.player.shoot_delay = max(self.player.shoot_delay - 100, 100)
        elif type == 'shield':
            self.player.shield_timer = 300 # 5 seconds at 60 FPS

    def reset_positions(self):
        # Move player back and clear bullets if a life is lost
        self.player.rect.centerx = SCREEN_WIDTH // 2
        self.player_bullets.empty()
        self.enemy_bullets.empty()

    def draw(self):
        # Calculate screen shake
        offset_x = random.randint(-self.shake_amount, self.shake_amount) if self.shake_amount > 0 else 0
        offset_y = random.randint(-self.shake_amount, self.shake_amount) if self.shake_amount > 0 else 0
        
        # Draw everything on the display surface first
        self.display_surface.fill(BLACK)
        
        # Draw Starfield on display surface
        for star in self.stars:
            size = 1 if star[2] < 2 else 2
            pygame.draw.circle(self.display_surface, (150, 150, 150), (int(star[0]), int(star[1])), size)

        if self.state == 'MENU':
            self.draw_text("SPACE INVADERS", self.font_large, WHITE, SCREEN_WIDTH // 2, 200, self.display_surface)
            self.draw_text("Press SPACE or Click to Start", self.font_medium, GREEN, SCREEN_WIDTH // 2, 350, self.display_surface)
            self.draw_text(f"High Score: {self.high_score}", self.font_small, WHITE, SCREEN_WIDTH // 2, 450, self.display_surface)
            
        elif self.state == 'PLAYING' or self.state == 'PAUSED':
            self.bunkers.draw(self.display_surface)
            self.powerups.draw(self.display_surface)
            self.player_group.draw(self.display_surface)
            self.enemy_group.draw(self.display_surface)
            self.player_bullets.draw(self.display_surface)
            self.enemy_bullets.draw(self.display_surface)
            self.explosions.draw(self.display_surface)
            self.mystery_ship.draw(self.display_surface)
            
            # UI
            self.draw_text(f"Score: {self.score}", self.font_small, WHITE, 70, 20, self.display_surface)
            self.draw_text(f"Lives: {self.lives}", self.font_small, RED, SCREEN_WIDTH - 70, 20, self.display_surface)
            self.draw_text(f"Level: {self.level}", self.font_small, YELLOW, SCREEN_WIDTH // 2, 20, self.display_surface)
            
            # Boss Health Bar
            for enemy in self.enemy_group:
                if isinstance(enemy, Boss):
                    pygame.draw.rect(self.display_surface, RED, (SCREEN_WIDTH//2 - 100, 50, 200, 10))
                    pygame.draw.rect(self.display_surface, GREEN, (SCREEN_WIDTH//2 - 100, 50, 200 * (enemy.health / enemy.max_health), 10))
                    self.draw_text("BOSS", self.font_small, WHITE, SCREEN_WIDTH // 2, 40, self.display_surface)

            if self.transition_timer > 0:
                self.draw_text(f"LEVEL {self.level} CLEARED!", self.font_medium, GREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, self.display_surface)
            
            if self.state == 'PAUSED':
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                self.display_surface.blit(overlay, (0,0))
                self.draw_text("PAUSED", self.font_large, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, self.display_surface)
                self.draw_text("Press P to Resume", self.font_medium, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60, self.display_surface)

        elif self.state == 'GAMEOVER':
            self.draw_text("GAME OVER", self.font_large, RED, SCREEN_WIDTH // 2, 180, self.display_surface)
            self.draw_text(f"Final Score: {self.score}", self.font_medium, WHITE, SCREEN_WIDTH // 2, 260, self.display_surface)
            self.draw_text(f"Retrying Level {self.level}", self.font_small, YELLOW, SCREEN_WIDTH // 2, 320, self.display_surface)
            self.draw_text("Press SPACE to Replay", self.font_medium, GREEN, SCREEN_WIDTH // 2, 400, self.display_surface)
            self.draw_text("Press Q to Quit", self.font_medium, WHITE, SCREEN_WIDTH // 2, 460, self.display_surface)

        # Finally, blit the display surface to the screen with offset
        self.screen.blit(self.display_surface, (offset_x, offset_y))
        pygame.display.flip()

    def draw_text(self, text, font, color, x, y, surface=None):
        if surface is None:
            surface = self.screen
        img = font.render(text, True, color)
        rect = img.get_rect(center=(x, y))
        surface.blit(img, rect)

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()
