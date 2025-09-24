import pygame
import random
import math
import os

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter Deluxe")

# Colors
BACKGROUND = (10, 10, 40)
PLAYER_COLOR = (0, 200, 255)
ENEMY_COLOR = (255, 50, 50)
BULLET_COLOR = (255, 220, 0)
PARTICLE_COLOR = (255, 220, 0)
TEXT_COLOR = (230, 230, 230)
POWERUP_COLOR = (50, 255, 100)
BOSS_COLOR = (200, 50, 150)
COMBO_COLORS = [(255, 50, 50), (255, 150, 50), (255, 255, 50), (150, 255, 50), (50, 255, 255)]

# Player class
class Player:
    def __init__(self):
        self.radius = 20
        self.x = WIDTH // 2
        self.y = HEIGHT - 60
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.shoot_cooldown = 0
        self.power_level = 1
        self.power_timer = 0
        self.invulnerable = 0
        self.special_ability_cooldown = 0
        self.special_ability_ready = True
        
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x - self.radius > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x + self.radius < WIDTH:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y - self.radius > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y + self.radius < HEIGHT:
            self.y += self.speed
            
    def shoot(self, bullets):
        if self.shoot_cooldown <= 0:
            if self.power_level == 1:
                bullets.append(Bullet(self.x, self.y - self.radius, 0, -10, BULLET_COLOR))
            elif self.power_level == 2:
                bullets.append(Bullet(self.x - 15, self.y - self.radius, 0, -10, BULLET_COLOR))
                bullets.append(Bullet(self.x + 15, self.y - self.radius, 0, -10, BULLET_COLOR))
            else:
                bullets.append(Bullet(self.x - 20, self.y - self.radius, -1, -10, BULLET_COLOR))
                bullets.append(Bullet(self.x, self.y - self.radius, 0, -10, BULLET_COLOR))
                bullets.append(Bullet(self.x + 20, self.y - self.radius, 1, -10, BULLET_COLOR))
                
            self.shoot_cooldown = 15 - self.power_level * 2
            
    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0:
                self.power_level = 1
                
        if self.invulnerable > 0:
            self.invulnerable -= 1
            
        if self.special_ability_cooldown > 0:
            self.special_ability_cooldown -= 1
        else:
            self.special_ability_ready = True
        
    def draw(self):
        if self.invulnerable > 0 and self.invulnerable % 5 < 3:
            return
            
        pygame.draw.circle(screen, PLAYER_COLOR, (self.x, self.y), self.radius)
        pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius, 2)
        pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y - self.radius//2), 5)
        pygame.draw.rect(screen, PLAYER_COLOR, (self.x - 25, self.y, 10, 5))
        pygame.draw.rect(screen, PLAYER_COLOR, (self.x + 15, self.y, 10, 5))
        
    def power_up(self):
        self.power_level = min(4, self.power_level + 1)
        self.power_timer = 500
        
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)

# Enemy class
class Enemy:
    def __init__(self, enemy_type=0):
        self.type = enemy_type
        
        if enemy_type == 0:  # Basic enemy
            self.radius = random.randint(10, 15)
            self.x = random.randint(self.radius, WIDTH - self.radius)
            self.y = random.randint(-100, -self.radius)
            self.speed = random.uniform(1.0, 3.0)
            self.color = (random.randint(200, 255), random.randint(50, 100), random.randint(50, 100))
            self.health = 1
            self.shoot_chance = 0.005
            self.behavior = "straight"
        elif enemy_type == 1:  # Shooter enemy
            self.radius = 15
            self.x = random.randint(self.radius, WIDTH - self.radius)
            self.y = random.randint(-100, -self.radius)
            self.speed = random.uniform(1.0, 2.0)
            self.color = (random.randint(200, 255), random.randint(100, 150), random.randint(50, 100))
            self.health = 2
            self.shoot_chance = 0.02
            self.behavior = "straight"
        elif enemy_type == 2:  # Boss enemy
            self.radius = 40
            self.x = WIDTH // 2
            self.y = -self.radius
            self.speed = 1.0
            self.color = BOSS_COLOR
            self.health = 30
            self.shoot_chance = 0.08
            self.move_timer = 0
            self.move_direction = 1
            self.behavior = "boss"
        elif enemy_type == 3:  # Zigzag enemy
            self.radius = 12
            self.x = random.randint(self.radius, WIDTH - self.radius)
            self.y = random.randint(-100, -self.radius)
            self.speed = random.uniform(1.5, 2.5)
            self.color = (random.randint(150, 200), random.randint(150, 200), random.randint(50, 100))
            self.health = 2
            self.shoot_chance = 0.01
            self.behavior = "zigzag"
            self.direction = 1
            self.direction_timer = 0
        elif enemy_type == 4:  # Homing enemy
            self.radius = 10
            self.x = random.randint(self.radius, WIDTH - self.radius)
            self.y = random.randint(-100, -self.radius)
            self.speed = random.uniform(0.5, 1.5)
            self.color = (random.randint(200, 255), random.randint(100, 150), random.randint(200, 255))
            self.health = 1
            self.shoot_chance = 0.0
            self.behavior = "homing"
            self.homing_speed = 0.05
        
    def update(self, player_x=None, player_y=None):
        if self.behavior == "straight" or self.behavior == "shooter":
            self.y += self.speed
        elif self.behavior == "zigzag":
            self.y += self.speed
            self.direction_timer += 1
            if self.direction_timer > 30:
                self.direction *= -1
                self.direction_timer = 0
            self.x += self.direction * self.speed
        elif self.behavior == "homing" and player_x is not None and player_y is not None:
            dx = player_x - self.x
            dy = player_y - self.y
            distance = max(0.1, math.sqrt(dx*dx + dy*dy))
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
        elif self.behavior == "boss":
            self.move_timer += 1
            if self.move_timer > 60:
                self.move_timer = 0
                self.move_direction *= -1
                
            self.x += self.move_direction * self.speed
            if self.x < self.radius or self.x > WIDTH - self.radius:
                self.move_direction *= -1
                
            if self.y < 100:
                self.y += self.speed
                
        return self.y > HEIGHT + self.radius
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        
        if self.type == 1:
            pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius - 5, 1)
        elif self.type == 2:
            pygame.draw.circle(screen, (255, 255, 0), (self.x, self.y), self.radius - 10, 2)
            pygame.draw.circle(screen, (255, 100, 100), (self.x - 15, self.y - 10), 5)
            pygame.draw.circle(screen, (255, 100, 100), (self.x + 15, self.y - 10), 5)
        elif self.type == 3:
            pygame.draw.rect(screen, (255, 255, 255), (self.x - 8, self.y - 8, 16, 16), 1)
        elif self.type == 4:
            pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius, 1)
        
    def check_collision(self, player):
        distance = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        return distance < (self.radius + player.radius)
    
    def shoot(self, bullets):
        if random.random() < self.shoot_chance:
            if self.type == 2:
                bullets.append(EnemyBullet(self.x - 20, self.y + self.radius, 0, 5))
                bullets.append(EnemyBullet(self.x + 20, self.y + self.radius, 0, 5))
                bullets.append(EnemyBullet(self.x, self.y + self.radius, -1, 5))
                bullets.append(EnemyBullet(self.x, self.y + self.radius, 1, 5))
            else:
                bullets.append(EnemyBullet(self.x, self.y + self.radius, 0, 5))

# Bullet class
class Bullet:
    def __init__(self, x, y, dx, dy, color):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.radius = 3
        self.color = color
        
    def update(self):
        self.x += self.dx
        self.y += self.dy
        return self.y < 0 or self.y > HEIGHT or self.x < 0 or self.x > WIDTH
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
    def check_collision(self, enemy):
        distance = math.sqrt((self.x - enemy.x)**2 + (self.y - enemy.y)**2)
        return distance < (self.radius + enemy.radius)

# Enemy Bullet class
class EnemyBullet:
    def __init__(self, x, y, dx, dy):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.radius = 4
        self.color = (255, 50, 50)
        
    def update(self):
        self.x += self.dx
        self.y += self.dy
        return self.y < 0 or self.y > HEIGHT or self.x < 0 or self.x > WIDTH
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
    def check_collision(self, player):
        distance = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        return distance < (self.radius + player.radius)

# Particle effect class
class Particle:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.size = random.randint(2, 6)
        self.color = color or (
            random.randint(200, 255),
            random.randint(200, 255),
            random.randint(100, 200)
        )
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 3)
        self.speed_x = math.cos(angle) * speed
        self.speed_y = math.sin(angle) * speed
        self.life = random.randint(20, 40)
        
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size *= 0.95
        return self.life <= 0 or self.size < 0.5
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

# Power-up class
class PowerUp:
    def __init__(self, x, y, type):
        self.x = x
        self.y = y
        self.type = type  # 0 = health, 1 = power
        self.radius = 8
        self.speed = 2
        self.color = POWERUP_COLOR if type == 1 else (0, 200, 255)
        
    def update(self):
        self.y += self.speed
        return self.y > HEIGHT + self.radius
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        if self.type == 1:
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), self.radius - 3, 1)
            pygame.draw.rect(screen, (255, 255, 255), (self.x - 3, self.y - 1, 6, 2))
            pygame.draw.rect(screen, (255, 255, 255), (self.x - 1, self.y - 3, 2, 6))
        else:
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), self.radius - 3, 1)
            pygame.draw.rect(screen, (255, 255, 255), (self.x - 3, self.y - 1, 6, 2))

    def check_collision(self, player):
        distance = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        return distance < (self.radius + player.radius)

# Floating text class for visual feedback
class FloatingText:
    def __init__(self, x, y, text, color, size=20, duration=60):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.size = size
        self.duration = duration
        self.life = duration
        self.font = pygame.font.SysFont(None, size)
        
    def update(self):
        self.y -= 1
        self.life -= 1
        return self.life <= 0
        
    def draw(self, surface):
        alpha = int(255 * (self.life / self.duration))
        text_surface = self.font.render(self.text, True, self.color)
        text_surface.set_alpha(alpha)
        surface.blit(text_surface, (self.x - text_surface.get_width() // 2, self.y))

# Sound manager (placeholder for actual sounds)
class SoundManager:
    def __init__(self):
        self.sounds = {}
        
    def play(self, sound_name):
        # Placeholder for actual sound implementation
        pass

# Game class
class Game:
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.particles = []
        self.powerups = []
        self.floating_texts = []
        self.score = 0
        self.level = 1
        self.difficulty_level = 1
        self.difficulty_timer = 0
        self.combo = 0
        self.combo_timer = 0
        self.max_combo = 0
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        self.large_font = pygame.font.SysFont(None, 72)
        self.game_over = False
        self.enemy_spawn_timer = 0
        self.boss_spawned = False
        self.boss_defeated = False
        self.screen_shake = 0
        self.screen_shake_intensity = 0
        self.sound_manager = SoundManager()
        self.high_scores = self.load_high_scores()
        self.game_state = "menu"  # menu, playing, game_over
        
    def load_high_scores(self):
        try:
            if os.path.exists("highscores.txt"):
                with open("highscores.txt", "r") as file:
                    scores = [int(line.strip()) for line in file.readlines()]
                    return sorted(scores, reverse=True)[:5]
        except:
            pass
        return [0, 0, 0, 0, 0]
    
    def save_high_scores(self):
        try:
            with open("highscores.txt", "w") as file:
                for score in self.high_scores:
                    file.write(f"{score}\n")
        except:
            pass
        
    def add_high_score(self, score):
        self.high_scores.append(score)
        self.high_scores.sort(reverse=True)
        self.high_scores = self.high_scores[:5]
        self.save_high_scores()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if self.game_state == "menu":
                    if event.key == pygame.K_RETURN:
                        self.game_state = "playing"
                    elif event.key == pygame.K_ESCAPE:
                        return False
                elif self.game_state == "playing":
                    if event.key == pygame.K_SPACE:
                        self.player.shoot(self.bullets)
                    if event.key == pygame.K_q and self.player.special_ability_ready:
                        self.activate_special_ability()
                    if event.key == pygame.K_p:
                        self.game_state = "paused"
                elif self.game_state == "paused":
                    if event.key == pygame.K_p:
                        self.game_state = "playing"
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = "menu"
                elif self.game_state == "game_over":
                    if event.key == pygame.K_r:
                        self.__init__()
                        self.game_state = "playing"
                    elif event.key == pygame.K_m:
                        self.__init__()
                        self.game_state = "menu"
                    elif event.key == pygame.K_ESCAPE:
                        return False
                    
        if self.game_state == "playing":
            keys = pygame.key.get_pressed()
            self.player.move(keys)
            
            if keys[pygame.K_SPACE]:
                self.player.shoot(self.bullets)
            
        return True
        
    def update(self):
        if self.game_state != "playing":
            return
            
        self.player.update()
        
        # Update difficulty
        self.difficulty_timer += 1
        if self.difficulty_timer > 1000:
            self.difficulty_level += 1
            self.difficulty_timer = 0
            for enemy in self.enemies:
                enemy.speed *= 1.1
            
        # Update combo timer
        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo = 0
            
        # Spawn enemies
        self.enemy_spawn_timer += 1
        spawn_rate = max(5, 30 - min(25, self.level))
        
        if not self.boss_spawned and self.level % 5 == 0 and self.enemy_spawn_timer > 100:
            self.enemies.append(Enemy(2))
            self.boss_spawned = True
            self.enemy_spawn_timer = 0
            self.add_screen_shake(15, 20)
            self.floating_texts.append(FloatingText(
                WIDTH // 2, HEIGHT // 2, 
                f"BOSS LEVEL {self.level//5}", (255, 50, 50), 50, 90
            ))
        elif self.enemy_spawn_timer >= spawn_rate:
            enemy_type_chance = random.random()
            if self.level >= 5 and enemy_type_chance < 0.1:
                self.enemies.append(Enemy(4))
            elif self.level >= 3 and enemy_type_chance < 0.2:
                self.enemies.append(Enemy(3))
            elif enemy_type_chance < 0.7:
                self.enemies.append(Enemy(0))
            else:
                self.enemies.append(Enemy(1))
            self.enemy_spawn_timer = 0
            
        # Update enemies
        for enemy in self.enemies[:]:
            if enemy.behavior == "homing":
                if enemy.update(self.player.x, self.player.y):
                    self.enemies.remove(enemy)
            else:
                if enemy.update():
                    self.enemies.remove(enemy)
                    
            enemy.shoot(self.enemy_bullets)
                
            if enemy.check_collision(self.player) and self.player.invulnerable == 0:
                self.player.health -= 10
                self.player.invulnerable = 60
                self.add_screen_shake(5, 10)
                
                for _ in range(20):
                    self.particles.append(Particle(enemy.x, enemy.y, enemy.color))
                
                if self.player.health <= 0:
                    self.game_over = True
                    self.game_state = "game_over"
                    self.add_high_score(self.score)
                    
        # Update bullets
        for bullet in self.bullets[:]:
            if bullet.update():
                self.bullets.remove(bullet)
            else:
                for enemy in self.enemies[:]:
                    if bullet.check_collision(enemy):
                        enemy.health -= 1
                        if enemy.health <= 0:
                            self.destroy_enemy(enemy)
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        break
                        
        # Update enemy bullets
        for bullet in self.enemy_bullets[:]:
            if bullet.update():
                self.enemy_bullets.remove(bullet)
            elif bullet.check_collision(self.player) and self.player.invulnerable == 0:
                self.player.health -= 5
                self.player.invulnerable = 60
                self.add_screen_shake(3, 8)
                self.enemy_bullets.remove(bullet)
                
                if self.player.health <= 0:
                    self.game_over = True
                    self.game_state = "game_over"
                    self.add_high_score(self.score)
                    
        # Update particles
        for particle in self.particles[:]:
            if particle.update():
                self.particles.remove(particle)
                
        # Update power-ups
        for powerup in self.powerups[:]:
            if powerup.update():
                self.powerups.remove(powerup)
            elif powerup.check_collision(self.player):
                if powerup.type == 0:
                    self.player.heal(20)
                    self.floating_texts.append(FloatingText(
                        self.player.x, self.player.y - 30, 
                        "+20 HEALTH", (0, 255, 0), 25, 45
                    ))
                else:
                    self.player.power_up()
                    self.floating_texts.append(FloatingText(
                        self.player.x, self.player.y - 30, 
                        "POWER UP!", POWERUP_COLOR, 25, 45
                    ))
                self.powerups.remove(powerup)
                
        # Update floating texts
        for text in self.floating_texts[:]:
            if text.update():
                self.floating_texts.remove(text)
                
        # Level up every 200 points
        new_level = self.score // 200 + 1
        if new_level > self.level:
            old_level = self.level
            self.level = new_level
            self.boss_spawned = False
            self.boss_defeated = False
            
            if self.level % 3 == 0 and self.level > old_level:
                self.floating_texts.append(FloatingText(
                    WIDTH // 2, HEIGHT // 2, 
                    "NEW ENEMY TYPE!", (255, 200, 0), 40, 90
                ))
                
            self.difficulty_level = self.level
        
    def draw(self):
        # Apply screen shake
        shake_offset_x = 0
        shake_offset_y = 0
        if self.screen_shake > 0:
            shake_offset_x = random.randint(-self.screen_shake_intensity, self.screen_shake_intensity)
            shake_offset_y = random.randint(-self.screen_shake_intensity, self.screen_shake_intensity)
            self.screen_shake -= 1
        
        # Draw background
        screen.fill(BACKGROUND)
        
        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "playing" or self.game_state == "paused":
            self.draw_game(shake_offset_x, shake_offset_y)
            
            if self.game_state == "paused":
                self.draw_pause_menu()
        elif self.game_state == "game_over":
            self.draw_game_over()
            
        pygame.display.flip()
        
    def draw_menu(self):
        # Draw stars
        for i in range(100):
            x = (i * 7 + pygame.time.get_ticks() // 100) % WIDTH
            y = (i * 13) % HEIGHT
            size = (i % 3) + 1
            brightness = 150 + (i % 105)
            pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)
        
        # Draw title
        title = self.large_font.render("SPACE SHOOTER", True, (255, 255, 0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        
        # Draw menu options
        start_text = self.font.render("Press ENTER to Start", True, TEXT_COLOR)
        quit_text = self.font.render("Press ESC to Quit", True, TEXT_COLOR)
        screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, 300))
        screen.blit(quit_text, (WIDTH//2 - quit_text.get_width()//2, 350))
        
        # Draw high scores
        score_title = self.font.render("HIGH SCORES", True, (255, 200, 0))
        screen.blit(score_title, (WIDTH//2 - score_title.get_width()//2, 450))
        
        for i, score in enumerate(self.high_scores):
            score_text = self.small_font.render(f"{i+1}. {score}", True, TEXT_COLOR)
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 490 + i*25))
        
        # Draw controls
        controls = [
            "Controls:",
            "Arrow Keys - Move",
            "Space - Shoot",
            "Q - Special Ability",
            "P - Pause Game"
        ]
        
        for i, line in enumerate(controls):
            text = self.small_font.render(line, True, TEXT_COLOR)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, 400 + i*25))
        
    def draw_game(self, shake_offset_x, shake_offset_y):
        # Draw stars
        for i in range(100):
            x = (i * 7 + pygame.time.get_ticks() // 100) % WIDTH
            y = (i * 13) % HEIGHT
            size = (i % 3) + 1
            brightness = 150 + (i % 105)
            pygame.draw.circle(screen, (brightness, brightness, brightness), (x + shake_offset_x, y + shake_offset_y), size)
        
        # Draw player
        self.player.draw()
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.x += shake_offset_x
            enemy.y += shake_offset_y
            enemy.draw()
            enemy.x -= shake_offset_x
            enemy.y -= shake_offset_y
            
        # Draw bullets
        for bullet in self.bullets:
            bullet.x += shake_offset_x
            bullet.y += shake_offset_y
            bullet.draw()
            bullet.x -= shake_offset_x
            bullet.y -= shake_offset_y
            
        # Draw enemy bullets
        for bullet in self.enemy_bullets:
            bullet.x += shake_offset_x
            bullet.y += shake_offset_y
            bullet.draw()
            bullet.x -= shake_offset_x
            bullet.y -= shake_offset_y
            
        # Draw particles
        for particle in self.particles:
            particle.x += shake_offset_x
            particle.y += shake_offset_y
            particle.draw()
            particle.x -= shake_offset_x
            particle.y -= shake_offset_y
            
        # Draw power-ups
        for powerup in self.powerups:
            powerup.x += shake_offset_x
            powerup.y += shake_offset_y
            powerup.draw()
            powerup.x -= shake_offset_x
            powerup.y -= shake_offset_y
            
        # Draw floating texts
        for text in self.floating_texts:
            text.draw(screen)
            
        # Draw UI
        health_text = self.font.render(f"Health: {self.player.health}", True, TEXT_COLOR)
        score_text = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        level_text = self.font.render(f"Level: {self.level}", True, TEXT_COLOR)
        power_text = self.font.render(f"Power: {self.player.power_level}", True, TEXT_COLOR)
        combo_text = self.font.render(f"Combo: {self.combo}x", True, COMBO_COLORS[min(4, self.combo // 5)])
        
        screen.blit(health_text, (10, 10))
        screen.blit(score_text, (10, 50))
        screen.blit(level_text, (10, 90))
        screen.blit(power_text, (10, 130))
        screen.blit(combo_text, (10, 170))
        
        # Draw health bar
        pygame.draw.rect(screen, (100, 100, 100), (WIDTH - 150, 20, 130, 20))
        pygame.draw.rect(screen, (0, 200, 0), (WIDTH - 150, 20, 130 * self.player.health / self.player.max_health, 20))
        pygame.draw.rect(screen, (200, 200, 200), (WIDTH - 150, 20, 130, 20), 2)
        
        # Draw power level indicator
        if self.player.power_level > 1:
            pygame.draw.rect(screen, (100, 100, 100), (WIDTH - 150, 50, 130, 10))
            pygame.draw.rect(screen, POWERUP_COLOR, (WIDTH - 150, 50, 130 * self.player.power_timer / 500, 10))
            
        # Draw special ability indicator
        pygame.draw.rect(screen, (100, 100, 100), (WIDTH - 150, 70, 130, 10))
        if self.player.special_ability_ready:
            pygame.draw.rect(screen, (255, 200, 0), (WIDTH - 150, 70, 130, 10))
        else:
            pygame.draw.rect(screen, (200, 100, 0), (WIDTH - 150, 70, 130 * (300 - self.player.special_ability_cooldown) / 300, 10))
            
        # Draw ability key hint
        ability_text = self.small_font.render("Q: Special Ability", True, (200, 200, 0))
        screen.blit(ability_text, (WIDTH - 150, 85))
        
        # Draw boss warning
        if self.level % 5 == 0 and not self.boss_defeated and not self.boss_spawned:
            boss_text = self.font.render("BOSS INCOMING!", True, (255, 50, 50))
            screen.blit(boss_text, (WIDTH//2 - boss_text.get_width()//2, 50))
            
    def draw_pause_menu(self):
        # Draw semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Draw pause text
        pause_text = self.large_font.render("PAUSED", True, (255, 255, 0))
        screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2 - 50))
        
        # Draw instructions
        resume_text = self.font.render("Press P to Resume", True, TEXT_COLOR)
        menu_text = self.font.render("Press ESC for Main Menu", True, TEXT_COLOR)
        screen.blit(resume_text, (WIDTH//2 - resume_text.get_width()//2, HEIGHT//2 + 50))
        screen.blit(menu_text, (WIDTH//2 - menu_text.get_width()//2, HEIGHT//2 + 100))
        
    def draw_game_over(self):
        # Draw semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Draw game over text
        game_over_text = self.large_font.render("GAME OVER", True, (255, 50, 50))
        screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, 100))
        
        # Draw final stats
        final_score = self.font.render(f"Final Score: {self.score}", True, TEXT_COLOR)
        max_combo = self.font.render(f"Max Combo: {self.max_combo}x", True, TEXT_COLOR)
        screen.blit(final_score, (WIDTH//2 - final_score.get_width()//2, 200))
        screen.blit(max_combo, (WIDTH//2 - max_combo.get_width()//2, 240))
        
        # Draw high scores
        score_title = self.font.render("HIGH SCORES", True, (255, 200, 0))
        screen.blit(score_title, (WIDTH//2 - score_title.get_width()//2, 300))
        
        for i, score in enumerate(self.high_scores):
            color = (255, 255, 0) if score == self.score else TEXT_COLOR
            score_text = self.small_font.render(f"{i+1}. {score}", True, color)
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 340 + i*25))
        
        # Draw options
        restart_text = self.small_font.render("Press R to Restart", True, TEXT_COLOR)
        menu_text = self.small_font.render("Press M for Menu", True, TEXT_COLOR)
        quit_text = self.small_font.render("Press ESC to Quit", True, TEXT_COLOR)
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, 500))
        screen.blit(menu_text, (WIDTH//2 - menu_text.get_width()//2, 530))
        screen.blit(quit_text, (WIDTH//2 - quit_text.get_width()//2, 560))
        
    def destroy_enemy(self, enemy):
        # Handle enemy destruction with combo system
        self.combo += 1
        self.combo_timer = 180
        
        # Calculate score with combo multiplier
        points = 10 * (enemy.type + 1) * (1 + self.combo * 0.1)
        self.score += int(points)
        
        # Update max combo
        self.max_combo = max(self.max_combo, self.combo)
        
        # Show combo text if high enough
        if self.combo >= 5:
            self.floating_texts.append(FloatingText(
                enemy.x, enemy.y - 20, 
                f"{self.combo} COMBO!", COMBO_COLORS[min(4, self.combo // 5)], 25 + min(15, self.combo), 45
            ))
        
        # Create explosion particles
        for _ in range(30):
            self.particles.append(Particle(enemy.x, enemy.y, enemy.color))
            
        # Chance to spawn power-up
        if random.random() < 0.2:
            self.powerups.append(PowerUp(enemy.x, enemy.y, random.randint(0, 1)))
            
        # Check if boss was defeated
        if enemy.type == 2:
            self.boss_defeated = True
            self.score += 200
            self.add_screen_shake(20, 25)
            self.floating_texts.append(FloatingText(
                WIDTH // 2, HEIGHT // 2, 
                "BOSS DEFEATED!", (255, 200, 0), 50, 90
            ))
        
        # Remove enemy
        self.enemies.remove(enemy)
        
    def activate_special_ability(self):
        # Clear all enemies on screen
        for enemy in self.enemies[:]:
            self.destroy_enemy(enemy)
        
        # Add visual effect
        for _ in range(100):
            self.particles.append(Particle(self.player.x, self.player.y, (255, 255, 0)))
        
        # Set cooldown
        self.player.special_ability_ready = False
        self.player.special_ability_cooldown = 300
        
        # Show ability text
        self.floating_texts.append(FloatingText(
            self.player.x, self.player.y - 30, 
            "SPECIAL ABILITY!", (255, 200, 0), 30, 60
        ))
        
        # Screen shake
        self.add_screen_shake(10, 15)
        
    def add_screen_shake(self, intensity, duration):
        self.screen_shake = duration
        self.screen_shake_intensity = intensity
        
    def run(self):
        clock = pygame.time.Clock()
        running = True
        
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            clock.tick(60)

# Create and run the game
if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()