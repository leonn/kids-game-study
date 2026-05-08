import pygame
import random
import sys
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Fight")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

class Fighter:
    def __init__(self, x, y, is_player=True):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 70
        self.is_player = is_player
        self.health = 100
        self.max_health = 100
        self.speed = 5
        self.weapon_level = 1
        self.hero_level = 1
        self.damage = 10
        self.attack_cooldown = 0
        self.color = BLUE if is_player else RED
        self.attacking = False
        self.attack_type = "sword"
        self.attack_frame = 0
        self.attack_rect = None
        self.swing_angle = 0
        self.swing_active = False
        self.swing_radius = 50 + self.weapon_level * 5
        self.hit_targets = set()
        self.damage_applied = False

    def move(self, keys, enemies):
        if self.is_player:
            if keys[pygame.K_a] and self.x > 0:
                self.x -= self.speed
            if keys[pygame.K_d] and self.x < WIDTH - self.width:
                self.x += self.speed
            if keys[pygame.K_w] and self.y > 0:
                self.y -= self.speed
            if keys[pygame.K_s] and self.y < HEIGHT - self.height:
                self.y += self.speed

    def attack(self, targets, attack_type="sword"):
        if self.attack_cooldown == 0:
            self.attacking = True
            self.attack_type = attack_type
            self.attack_frame = 0
            self.hit_targets = set()
            self.damage_applied = False
            
            if attack_type == "sword":
                self.swing_active = True
                self.swing_angle = -90 if self.is_player else 90
                self.attack_cooldown = 30
            elif attack_type == "punch":
                self.attack_cooldown = 15
            elif attack_type == "kick":
                self.attack_cooldown = 20

    def update(self, targets=None):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.attack_cooldown < 20:
            self.attacking = False
            self.attack_rect = None
        
        if self.attacking:
            self.attack_frame += 1
            
            if self.attack_type == "sword":
                if self.swing_active:
                    swing_speed = 15
                    if self.is_player:
                        self.swing_angle += swing_speed
                        if self.swing_angle > 90:
                            self.swing_active = False
                    else:
                        self.swing_angle -= swing_speed
                        if self.swing_angle < -90:
                            self.swing_active = False
                    
                    if targets and self.swing_active:
                        self.check_swing_hit(targets)
            elif self.attack_type == "punch":
                if self.attack_frame == 8 and targets and not self.damage_applied:
                    self.check_punch_hit(targets)
            elif self.attack_type == "kick":
                if self.attack_frame == 10 and targets and not self.damage_applied:
                    self.check_kick_hit(targets)
    
    def check_swing_hit(self, targets):
        if self.damage_applied:
            return
            
        center_x = self.x + self.width // 2
        center_y = self.y + 30
        damage = self.damage * self.weapon_level * (1 + 0.1 * self.hero_level)
        
        for target in targets:
            if id(target) in self.hit_targets:
                continue
            
            target_center_x = target.x + target.width // 2
            target_center_y = target.y + target.height // 2
            
            distance = ((target_center_x - center_x) ** 2 + (target_center_y - center_y) ** 2) ** 0.5
            
            if distance <= self.swing_radius:
                dx = target_center_x - center_x
                dy = target_center_y - center_y
                angle = math.degrees(math.atan2(dy, dx))
                
                if self.is_player:
                    if angle >= -90 and angle <= self.swing_angle and dx > 0:
                        target.health -= int(damage)
                        self.hit_targets.add(id(target))
                        self.damage_applied = True
                else:
                    if angle <= 90 and angle >= self.swing_angle and dx < 0:
                        target.health -= int(damage)
                        self.hit_targets.add(id(target))
                        self.damage_applied = True
    
    def check_punch_hit(self, targets):
        center_x = self.x + self.width // 2
        center_y = self.y + 30
        damage = self.damage * self.hero_level
        
        punch_range = 30
        punch_rect = pygame.Rect(center_x - punch_range, center_y - punch_range, 
                                 punch_range * 2, punch_range * 2)
        
        for target in targets:
            if id(target) in self.hit_targets:
                continue
            
            target_rect = pygame.Rect(target.x, target.y, target.width, target.height)
            if punch_rect.colliderect(target_rect):
                target.health -= int(damage)
                self.hit_targets.add(id(target))
                self.damage_applied = True
    
    def check_kick_hit(self, targets):
        center_x = self.x + self.width // 2
        center_y = self.y + 50
        damage = self.damage * self.hero_level * 1.5
        
        kick_range = 35
        kick_rect = pygame.Rect(center_x - kick_range, center_y - kick_range,
                                kick_range * 2, kick_range * 2)
        
        for target in targets:
            if id(target) in self.hit_targets:
                continue
            
            target_rect = pygame.Rect(target.x, target.y, target.width, target.height)
            if kick_rect.colliderect(target_rect):
                target.health -= int(damage)
                self.hit_targets.add(id(target))
                self.damage_applied = True

    def draw(self, surface):
        body_color = self.color
        if self.attacking:
            body_color = YELLOW
        
        body_x, body_y = self.x, self.y
        body_w, body_h = self.width, self.height
        
        center_x = body_x + body_w // 2
        center_y = body_y + 30
        head_center_y = body_y + 10
        body_top_y = body_y + 20
        body_bottom_y = body_y + 50
        
        pygame.draw.circle(surface, body_color, (center_x, head_center_y), 10)
        
        pygame.draw.circle(surface, WHITE, (center_x - 4, head_center_y - 1), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 4, head_center_y - 1), 3)
        
        pygame.draw.circle(surface, BLACK, (center_x - 4, head_center_y - 1), 1)
        pygame.draw.circle(surface, BLACK, (center_x + 4, head_center_y - 1), 1)
        
        pygame.draw.line(surface, body_color, (center_x, body_top_y), (center_x, body_bottom_y), 4)
        
        arm_y = body_y + 30
        if self.attacking and self.attack_type == "punch":
            punch_extension = min(30, self.attack_frame * 5)
            direction = 1 if self.is_player else -1
            pygame.draw.line(surface, body_color, (center_x, arm_y), 
                           (center_x - 20, arm_y + 10), 3)
            pygame.draw.line(surface, (255, 200, 100), (center_x, arm_y),
                           (center_x + (20 + punch_extension) * direction, arm_y), 4)
            
            if self.attack_frame > 5:
                pygame.draw.circle(surface, (255, 200, 100), 
                                  (int(center_x + (20 + punch_extension) * direction), int(arm_y)), 8)
        elif self.attacking and self.attack_type == "kick":
            kick_extension = min(25, self.attack_frame * 4)
            direction = 1 if self.is_player else -1
            pygame.draw.line(surface, body_color, (center_x, arm_y), 
                           (center_x - 20, arm_y + 10), 3)
            pygame.draw.line(surface, body_color, (center_x, arm_y), 
                           (center_x + 20, arm_y + 10), 3)
            
            pygame.draw.line(surface, body_color, (center_x, body_bottom_y), 
                           (center_x - 15, body_bottom_y + 25), 3)
            pygame.draw.line(surface, (255, 150, 100), (center_x, body_bottom_y),
                           (center_x + (15 + kick_extension) * direction, body_bottom_y + 20), 4)
            
            if self.attack_frame > 6:
                pygame.draw.circle(surface, (255, 150, 100), 
                                  (int(center_x + (15 + kick_extension) * direction), 
                                   int(body_bottom_y + 20)), 10)
        elif self.swing_active:
            pygame.draw.line(surface, body_color, (center_x, arm_y), 
                           (center_x - 20, arm_y + 10), 3)
            pygame.draw.line(surface, body_color, (center_x, arm_y), 
                           (center_x + 20, arm_y + 10), 3)
            
            swing_rect = pygame.Rect(center_x - self.swing_radius, center_y - self.swing_radius,
                                    self.swing_radius * 2, self.swing_radius * 2)
            
            if self.is_player:
                start_angle = math.radians(-90)
                end_angle = math.radians(self.swing_angle)
                pygame.draw.arc(surface, (192, 192, 192), swing_rect, start_angle, end_angle, 4)
            else:
                start_angle = math.radians(90)
                end_angle = math.radians(self.swing_angle)
                pygame.draw.arc(surface, (192, 192, 192), swing_rect, end_angle, start_angle, 4)
            
            swing_wave_radius = self.swing_radius + 15
            wave_rect = pygame.Rect(center_x - swing_wave_radius, center_y - swing_wave_radius,
                                   swing_wave_radius * 2, swing_wave_radius * 2)
            
            wave_color = (220, 220, 220)
            if self.is_player:
                pygame.draw.arc(surface, wave_color, wave_rect, start_angle, end_angle, 2)
            else:
                pygame.draw.arc(surface, wave_color, wave_rect, end_angle, start_angle, 2)
        else:
            pygame.draw.line(surface, body_color, (center_x, arm_y), (center_x - 20, arm_y + 10), 3)
            pygame.draw.line(surface, body_color, (center_x, arm_y), (center_x + 20, arm_y + 10), 3)
            
            pygame.draw.line(surface, body_color, (center_x, body_bottom_y), 
                           (center_x - 15, body_bottom_y + 25), 3)
            pygame.draw.line(surface, body_color, (center_x, body_bottom_y), 
                           (center_x + 15, body_bottom_y + 25), 3)
            
            if self.is_player or not self.is_player:
                sword_length = 30 + self.weapon_level * 5
                if self.is_player:
                    sword_start_x = center_x + 20
                    sword_end_x = sword_start_x + sword_length
                else:
                    sword_start_x = center_x - 20
                    sword_end_x = sword_start_x - sword_length
                sword_y = arm_y + 10
                
                pygame.draw.line(surface, (192, 192, 192), (sword_start_x, sword_y), 
                               (sword_end_x, sword_y), 4)
                
                if self.is_player:
                    handle_x = sword_start_x - 8
                else:
                    handle_x = sword_start_x + 8
                pygame.draw.line(surface, (139, 69, 19), (handle_x, sword_y - 6), 
                               (handle_x, sword_y + 6), 5)
        
        health_bar_width = (self.health / self.max_health) * self.width
        pygame.draw.rect(surface, GREEN, (self.x, self.y - 10, health_bar_width, 5))
        pygame.draw.rect(surface, RED, (self.x + health_bar_width, self.y - 10, self.width - health_bar_width, 5))

class Game:
    def __init__(self):
        self.player = Fighter(100, HEIGHT // 2, True)
        self.enemies = []
        self.stage = 1
        self.coins = 0
        self.game_state = "menu"
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 72)
        self.spawn_timer = 0

    def spawn_enemies(self):
        num_enemies = min(self.stage, 3)
        for i in range(num_enemies):
            enemy = Fighter(WIDTH - 100, random.randint(50, HEIGHT - 120), False)
            enemy.health = 50 + self.stage * 10
            enemy.max_health = enemy.health
            enemy.damage = 5 + self.stage * 2
            enemy.speed = int(2 + self.stage * 0.2)
            enemy.color = RED
            self.enemies.append(enemy)

    def enemy_ai(self):
        for enemy in self.enemies:
            if enemy.x > self.player.x:
                enemy.x -= enemy.speed
            if enemy.x < self.player.x:
                enemy.x += enemy.speed
            if enemy.y > self.player.y:
                enemy.y -= enemy.speed
            if enemy.y < self.player.y:
                enemy.y += enemy.speed
            
            distance = ((enemy.x - self.player.x) ** 2 + (enemy.y - self.player.y) ** 2) ** 0.5
            if distance < 80 and random.randint(0, 100) < 10:
                attack_type = random.choice(["sword", "punch", "kick"])
                enemy.attack([self.player], attack_type)

    def draw_upgrade_menu(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        surface.fill(BLACK)
        screen.blit(surface, (0, 0))
        
        title = self.title_font.render(f"Stage {self.stage} Complete!", True, YELLOW)
        coins_text = self.font.render(f"Coins: {self.coins}", True, GREEN)
        
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        screen.blit(coins_text, (WIDTH // 2 - coins_text.get_width() // 2, 150))
        
        upgrade_options = [
            f"[1] Upgrade Weapon (Level {self.player.weapon_level}) - 50 coins",
            f"[2] Upgrade Hero (Level {self.player.hero_level}) - 50 coins",
            f"[3] Upgrade Health (Current: {self.player.health}/{self.player.max_health}) - 50 coins",
            f"[4] Start Next Stage",
        ]
        
        for i, option in enumerate(upgrade_options):
            color = WHITE if self.coins >= 50 or i == 3 else GRAY
            text = self.font.render(option, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 250 + i * 50))

    def draw_menu(self):
        screen.fill(BLACK)
        title = self.title_font.render("THE FIGHT", True, RED)
        start_text = self.font.render("Press SPACE to Start", True, WHITE)
        controls1 = self.font.render("W, A, S, D - Move", True, GRAY)
        controls2 = self.font.render("SPACE - Sword Attack", True, GRAY)
        controls3 = self.font.render("P - Punch | K - Kick", True, GRAY)
        
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
        screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, 250))
        screen.blit(controls1, (WIDTH // 2 - controls1.get_width() // 2, 350))
        screen.blit(controls2, (WIDTH // 2 - controls2.get_width() // 2, 390))
        screen.blit(controls3, (WIDTH // 2 - controls3.get_width() // 2, 430))

    def draw_game_over(self):
        screen.fill(BLACK)
        title = self.title_font.render("GAME OVER", True, RED)
        stage_text = self.font.render(f"You reached Stage {self.stage}", True, WHITE)
        restart_text = self.font.render("Press R to Restart", True, GRAY)
        
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        screen.blit(stage_text, (WIDTH // 2 - stage_text.get_width() // 2, 300))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 400))

    def draw_hud(self):
        stage_text = self.font.render(f"Stage: {self.stage}", True, WHITE)
        coins_text = self.font.render(f"Coins: {self.coins}", True, YELLOW)
        stats = self.font.render(f"HP: {self.player.health}/{self.player.max_health}", True, GREEN)
        attack_text = self.font.render(f"Last: {self.player.attack_type.title()}", True, (200, 200, 200))
        weapon_text = self.font.render(f"Weapon Lv: {self.player.weapon_level}", True, (192, 192, 192))
        hero_text = self.font.render(f"Hero Lv: {self.player.hero_level}", True, (192, 192, 192))
        
        screen.blit(stage_text, (10, 10))
        screen.blit(coins_text, (10, 50))
        screen.blit(stats, (10, 90))
        screen.blit(attack_text, (10, 130))
        screen.blit(weapon_text, (10, 170))
        screen.blit(hero_text, (10, 210))

    def handle_upgrades(self, key):
        if key == pygame.K_1 and self.coins >= 50:
            self.coins -= 50
            self.player.weapon_level += 1
            self.player.swing_radius = 50 + self.player.weapon_level * 5
        elif key == pygame.K_2 and self.coins >= 50:
            self.coins -= 50
            self.player.hero_level += 1
            self.player.damage += 2
        elif key == pygame.K_3 and self.coins >= 50:
            self.coins -= 50
            self.player.max_health += 25
            self.player.health = min(self.player.health + 25, self.player.max_health)
        elif key == pygame.K_4:
            self.stage += 1
            self.enemies = []
            self.spawn_enemies()
            self.game_state = "playing"

    def run(self):
        clock = pygame.time.Clock()
        self.spawn_enemies()
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.game_state == "menu":
                        if event.key == pygame.K_SPACE:
                            self.game_state = "playing"
                    elif self.game_state == "playing":
                        if event.key == pygame.K_SPACE:
                            self.player.attack(self.enemies, "sword")
                        elif event.key == pygame.K_p:
                            self.player.attack(self.enemies, "punch")
                        elif event.key == pygame.K_k:
                            self.player.attack(self.enemies, "kick")
                    elif self.game_state == "upgrade":
                        self.handle_upgrades(event.key)
                    elif self.game_state == "gameover":
                        if event.key == pygame.K_r:
                            self.__init__()
                            self.spawn_enemies()

            if self.game_state == "playing":
                keys = pygame.key.get_pressed()
                self.player.move(keys, self.enemies)
                self.player.update(self.enemies)
                self.enemy_ai()
                
                for enemy in self.enemies[:]:
                    enemy.update([self.player])
                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                
                if self.player.health <= 0:
                    self.game_state = "gameover"
                
                if not self.enemies:
                    self.coins += 50
                    self.game_state = "upgrade"

                screen.fill(BLACK)
                self.player.draw(screen)
                for enemy in self.enemies:
                    enemy.draw(screen)
                self.draw_hud()

            elif self.game_state == "menu":
                self.draw_menu()
            elif self.game_state == "upgrade":
                self.draw_upgrade_menu()
            elif self.game_state == "gameover":
                self.draw_game_over()

            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()
