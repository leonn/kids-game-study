"""Character-specific specials and their visual sequences."""

import math
import random
import pygame

from effects import Explosion
from game_config import HEIGHT, MAX_HEALTH, PLAYER_SIZE, TRANSFORMATIONS, WIDTH

def gogeta_stardust(self, opponent):
    """Throw Stardust, Gogeta's light-purple energy sphere."""
    if self.is_defending or self.cooldown > 0 or self.ki < 30 or self.stardust:
        return
    start_x = self.rect.centerx + self.facing * 34
    start_y = self.rect.centery - 18
    dx = opponent.rect.centerx - start_x
    dy = opponent.rect.centery - start_y
    distance = max(1, abs(dx) + abs(dy))
    self.stardust = {
        'x': float(start_x), 'y': float(start_y),
        'vx': dx * 20 / distance, 'vy': dy * 20 / distance,
    }
    self.set_state('attack', 20)
    self.ki -= 30
    self.cooldown = 45

def gogeta_beam_barrage(self, opponent):
    """Teleport over the opponent, then fire blue beams for six seconds."""
    if self.is_defending or self.cooldown > 0 or self.ki < 30 or self.gogeta_barrage_timer or self.gogeta_barrage_pending:
        return
    target_x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.centerx - PLAYER_SIZE // 2))
    target_y = max(0, opponent.rect.top - 120)
    self.facing = 1 if opponent.rect.centerx >= self.rect.centerx else -1
    self.teleport_target = (target_x, target_y)
    self.gogeta_barrage_target = opponent
    self.gogeta_barrage_pending = True
    self.gogeta_barrage_was_flying = self.is_flying
    self.is_flying = True
    self.vel_y = 0
    self.set_state('teleport', 375)
    self.ki -= 30
    self.cooldown = 390

def gogeta_attack_hit(self, opponent, explosions):
    if self.stardust:
        stardust_rect = pygame.Rect(int(self.stardust['x']) - 24, int(self.stardust['y']) - 24, 48, 48)
        if stardust_rect.colliderect(opponent.rect):
            opponent.take_damage(self.gogeta_special_damage() * self.get_damage_mult(), 24)
            explosions.append(Explosion(int(self.stardust['x']), int(self.stardust['y']), (210, 170, 255)))
            self.stardust = None

    if self.gogeta_barrage_timer > 0 and self.gogeta_barrage_target is opponent and self.gogeta_barrage_timer % 30 == 0:
        opponent.take_damage(self.gogeta_special_damage() / 12 * self.get_damage_mult(), 8)
        explosions.append(Explosion(opponent.rect.centerx, opponent.rect.centery, (60, 170, 255)))

def kamehameha_20x(self, opponent, explosions):
    screen = self.screen
    if self.is_defending: return
    if self.ki < 30: return
    ki_boost = self.ki / 30.0
    self.ki = 0
    self.set_state('attack', 80)
    mult = self.get_damage_mult() * ki_boost
    
    import math
    bg_snapshot = screen.copy()
    hand_pos = (self.rect.centerx + self.facing * 30, self.rect.centery - 10)
    
    # 1. Charge Phase (Two red spheres merging at the hands)
    for r in range(5, 75, 5):
        pygame.event.pump()
        screen.blit(bg_snapshot, (0, 0))
        self.draw()
        opponent.draw()
        
        # Left and right charging spheres (red)
        h1 = (hand_pos[0] - 15, hand_pos[1] - 10)
        h2 = (hand_pos[0] + 15, hand_pos[1] + 10)
        pygame.draw.circle(screen, (255, 0, 50), h1, r // 2)
        pygame.draw.circle(screen, (255, 200, 200), h1, r // 4)
        pygame.draw.circle(screen, (255, 0, 50), h2, r // 2)
        pygame.draw.circle(screen, (255, 200, 200), h2, r // 4)
        
        # Merged core starting to expand
        if r > 30:
            pygame.draw.circle(screen, (255, 0, 0), hand_pos, r - 20)
            pygame.draw.circle(screen, (255, 255, 255), hand_pos, (r - 20) // 2)
            
        # Charging lightning/sparks
        for _ in range(4):
            angle = random.uniform(0, 2 * math.pi)
            length = random.randint(r, r + 20)
            ex = int(hand_pos[0] + math.cos(angle) * length)
            ey = int(hand_pos[1] + math.sin(angle) * length)
            pygame.draw.line(screen, (255, 50, 50), hand_pos, (ex, ey), 2)
            
        pygame.display.flip()
        pygame.time.wait(25)
        
    # 2. Firing Phase (Giant Red Beam: "20x Kamehameha!!!")
    beam_y = self.rect.centery - 45 # Make the beam taller/thicker
    for w in range(20, 130, 15):
        pygame.event.pump()
        screen.blit(bg_snapshot, (0, 0))
        self.draw()
        opponent.draw()
        
        if self.facing == 1:
            beam_rect = pygame.Rect(hand_pos[0], beam_y - w//2, WIDTH - hand_pos[0], w)
            impact_pos = (opponent.rect.centerx, opponent.rect.centery)
        else:
            beam_rect = pygame.Rect(0, beam_y - w//2, hand_pos[0], w)
            impact_pos = (opponent.rect.centerx, opponent.rect.centery)
            
        # Giant red/crimson beam
        pygame.draw.rect(screen, (255, 0, 50), beam_rect)
        pygame.draw.rect(screen, (255, 100, 100), beam_rect.inflate(0, -w//3))
        pygame.draw.rect(screen, (255, 255, 255), beam_rect.inflate(0, -2*w//3))
        
        # Giant impact flare
        pygame.draw.circle(screen, (255, 0, 50), impact_pos, w + 30)
        pygame.draw.circle(screen, (255, 150, 150), impact_pos, w + 10)
        pygame.draw.circle(screen, (255, 255, 255), impact_pos, w)
        
        # Massive Screen Shake
        shake_x = random.randint(-15, 15)
        shake_y = random.randint(-15, 15)
        shake_surf = pygame.Surface((WIDTH, HEIGHT))
        shake_surf.blit(screen, (shake_x, shake_y))
        screen.blit(shake_surf, (0, 0))
        
        pygame.display.flip()
        pygame.time.wait(20)
        
    # 3. Explosion Phase
    opponent.rect.x += self.facing * 120
    opponent.rect.x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.x))
    
    for r in range(60, 360, 30):
        pygame.event.pump()
        screen.blit(bg_snapshot, (0, 0))
        self.draw()
        opponent.draw()
        
        pygame.draw.circle(screen, (255, 0, 50), impact_pos, r + 20)
        pygame.draw.circle(screen, (255, 100, 100), impact_pos, r)
        pygame.draw.circle(screen, (255, 255, 255), impact_pos, r - 30)
        
        # Stronger screen shake on impact
        shake_x = random.randint(-18, 18)
        shake_y = random.randint(-18, 18)
        shake_surf = pygame.Surface((WIDTH, HEIGHT))
        shake_surf.blit(screen, (shake_x, shake_y))
        screen.blit(shake_surf, (0, 0))
        
        pygame.display.flip()
        pygame.time.wait(25)
        
    # Spawn persistent explosion particles
    for _ in range(12):
        explosions.append(Explosion(impact_pos[0] + random.randint(-50, 50), impact_pos[1] + random.randint(-50, 50), (255, 0, 50)))
        explosions.append(Explosion(impact_pos[0] + random.randint(-50, 50), impact_pos[1] + random.randint(-50, 50), (255, 100, 100)))
        
    dmg = 135
    opponent.take_damage(dmg * mult, 40)

def kamehameha_hit(self, opponent, explosions):
    if self.is_base_goku_kamehameha() and self.state == 'kamehameha':
        hit_rect = self.get_base_goku_kamehameha_hit_rect()
        if hit_rect and self.frame_timer == 0 and hit_rect.colliderect(opponent.rect):
            mult = self.get_damage_mult() * getattr(self, 'current_ki_mult', 1.0)
            opponent.take_damage(10 * mult, 8)
            explosions.append(Explosion(opponent.rect.centerx, opponent.rect.centery, self.color))
        return

    beam_rect = self.get_beam_rect()
    if beam_rect:
        mult = self.get_damage_mult() * getattr(self, 'current_ki_mult', 1.0)
        if beam_rect.colliderect(opponent.rect):
            self.beam_stopped = True
            if self.beam_timer % 4 == 0:
                dmg = 8
                if self.char['name'] == 'Goku': dmg = 10
                elif self.char['name'] == 'Vegeta': dmg = 12
                elif self.char['name'] == 'Goku Black': dmg = 11
                elif self.char['name'] == 'Vegito': dmg = 15
                elif self.char['name'] == 'Gohan': dmg = 13
                opponent.take_damage(dmg * mult, 8)
                explosions.append(Explosion(opponent.rect.centerx, opponent.rect.centery, self.color))

def special1(self, opponent, explosions):
    screen = self.screen
    if self.char['name'] == 'Gogeta':
        self.gogeta_stardust(opponent)
        return
    if self.is_defending: return
    if self.ki < 30: return
    ki_boost = self.ki / 30.0
    self.ki = 0
    self.set_state('attack', 30)
    mult = self.get_damage_mult() * ki_boost

    if self.char['name'] == 'Goku':
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.top - 80)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        
        # 1. Charge above head
        for r in range(10, 150, 15):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (0, 150, 255), start_pos, r + 5)
            pygame.draw.circle(screen, (180, 230, 255), start_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), start_pos, r - 15)
            pygame.display.flip()
            pygame.time.wait(50)
        
        # 2. Throwing it
        steps = 15
        for i in range(steps + 1):
            screen.blit(bg_snapshot, (0, 0))
            curr_x = start_pos[0] + (end_pos[0] - start_pos[0]) * (i / steps)
            curr_y = start_pos[1] + (end_pos[1] - start_pos[1]) * (i / steps)
            pygame.draw.circle(screen, (0, 150, 255), (int(curr_x), int(curr_y)), 155)
            pygame.draw.circle(screen, (180, 230, 255), (int(curr_x), int(curr_y)), 150)
            pygame.draw.circle(screen, (255, 255, 255), (int(curr_x), int(curr_y)), 135)
            pygame.display.flip()
            pygame.time.wait(30)

        # 3. Massive Impact
        for r in range(150, 500, 50):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (255, 255, 255), end_pos, r)
            pygame.draw.circle(screen, (0, 200, 255), end_pos, r + 20, 5)
            pygame.display.flip()
            pygame.time.wait(40)
        dmg = 120 # Even more damage for the improved animation!
    elif self.char['name'] == 'Baby':
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.top - 80)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        
        # 1. Charge above head (Black and Gray)
        for r in range(10, 150, 15):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (20, 20, 20), start_pos, r + 5)
            pygame.draw.circle(screen, (100, 100, 100), start_pos, r)
            pygame.draw.circle(screen, (50, 50, 50), start_pos, r - 15)
            pygame.display.flip()
            pygame.time.wait(50)
        
        # 2. Throwing it
        steps = 15
        for i in range(steps + 1):
            screen.blit(bg_snapshot, (0, 0))
            curr_x = start_pos[0] + (end_pos[0] - start_pos[0]) * (i / steps)
            curr_y = start_pos[1] + (end_pos[1] - start_pos[1]) * (i / steps)
            pygame.draw.circle(screen, (20, 20, 20), (int(curr_x), int(curr_y)), 155)
            pygame.draw.circle(screen, (100, 100, 100), (int(curr_x), int(curr_y)), 150)
            pygame.draw.circle(screen, (50, 50, 50), (int(curr_x), int(curr_y)), 135)
            pygame.display.flip()
            pygame.time.wait(30)

        # 3. Massive Impact
        for r in range(150, 500, 50):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (10, 10, 10), end_pos, r)
            pygame.draw.circle(screen, (150, 150, 150), end_pos, r + 20, 5)
            pygame.display.flip()
            pygame.time.wait(40)
        dmg = 115 # Massive damage
    elif self.char['name'] == 'Freeza':
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.top - 80)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        
        # 1. Charge above head (Black and Purple)
        for r in range(10, 150, 15):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (30, 0, 50), start_pos, r + 5)
            pygame.draw.circle(screen, (120, 0, 180), start_pos, r)
            pygame.draw.circle(screen, (20, 0, 30), start_pos, r - 15)
            pygame.display.flip()
            pygame.time.wait(50)
        
        # 2. Throwing it
        steps = 15
        for i in range(steps + 1):
            screen.blit(bg_snapshot, (0, 0))
            curr_x = start_pos[0] + (end_pos[0] - start_pos[0]) * (i / steps)
            curr_y = start_pos[1] + (end_pos[1] - start_pos[1]) * (i / steps)
            pygame.draw.circle(screen, (30, 0, 50), (int(curr_x), int(curr_y)), 155)
            pygame.draw.circle(screen, (120, 0, 180), (int(curr_x), int(curr_y)), 150)
            pygame.draw.circle(screen, (20, 0, 30), (int(curr_x), int(curr_y)), 135)
            pygame.display.flip()
            pygame.time.wait(30)

        # 3. Massive Impact
        for r in range(150, 500, 50):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (80, 0, 120), end_pos, r)
            pygame.draw.circle(screen, (0, 0, 0), end_pos, r + 20, 5)
            pygame.display.flip()
            pygame.time.wait(40)
        dmg = 110 # High damage
    elif self.char['name'] == 'Broly':
        bg_snapshot = screen.copy()
        # Mouth beam position
        start_pos = (self.rect.centerx, self.rect.centery - 10)
        
        # 1. Charge in mouth
        for r in range(5, 60, 10):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (0, 255, 0), start_pos, r)
            pygame.draw.circle(screen, (200, 255, 200), start_pos, r - 5)
            pygame.display.flip()
            pygame.time.wait(40)
        
        # 2. Fire huge beam
        for w in range(20, 150, 20):
            screen.blit(bg_snapshot, (0, 0))
            beam_rect = pygame.Rect(start_pos[0] if self.facing == 1 else 0, start_pos[1] - w//2, 
                                    WIDTH - start_pos[0] if self.facing == 1 else start_pos[0], w)
            pygame.draw.rect(screen, (0, 255, 0), beam_rect)
            pygame.draw.rect(screen, (200, 255, 200), beam_rect.inflate(0, -w//3))
            # Screen shake effect
            shake = screen.copy()
            screen.blit(shake, (random.randint(-10, 10), random.randint(-10, 10)))
            pygame.display.flip()
            pygame.time.wait(30)
        dmg = 100 # Adjusted damage
    elif self.char['name'] == 'Jiren':
        import math
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx + self.facing * 25, self.rect.centery - 20)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        for radius in range(15, 105, 10):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (255, 90, 0), start_pos, radius + 12)
            pygame.draw.circle(screen, (255, 170, 20), start_pos, radius)
            pygame.draw.circle(screen, (255, 235, 120), start_pos, radius - 12)
            pygame.display.flip()
            pygame.time.wait(30)
        for step in range(16):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            progress = step / 15
            x = int(start_pos[0] + (end_pos[0] - start_pos[0]) * progress)
            y = int(start_pos[1] + (end_pos[1] - start_pos[1]) * progress)
            pygame.draw.circle(screen, (255, 90, 0), (x, y), 100)
            pygame.draw.circle(screen, (255, 190, 30), (x, y), 86)
            pygame.draw.circle(screen, (255, 245, 150), (x, y), 65)
            pygame.display.flip()
            pygame.time.wait(25)
        for radius in range(100, 260, 25):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.circle(screen, (255, 90, 0), end_pos, radius)
            pygame.draw.circle(screen, (255, 210, 60), end_pos, radius - 18, 5)
            pygame.display.flip()
            pygame.time.wait(25)
        opponent.take_damage(115 * mult, 30)
        explosions.append(Explosion(end_pos[0], end_pos[1], (255, 100, 0)))
        dmg = 0
    elif self.char['name'] == 'Jiren':
        import math
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.centery)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        
        # 1. Charge Electro Eclipse Bomb (entirely black energy ball with black/red ki)
        for r in range(5, 50, 6):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            # Black and red outer aura/ki
            pygame.draw.circle(screen, (0, 0, 0), start_pos, r + 8)
            pygame.draw.circle(screen, (255, 0, 0), start_pos, r + 5, 2)
            
            # Central black energy ball
            pygame.draw.circle(screen, (10, 10, 10), start_pos, r + 3)
            pygame.draw.circle(screen, (0, 0, 0), start_pos, r, 1)
            pygame.draw.circle(screen, (20, 20, 20), start_pos, max(0, r - 6))
            
            # Swirling red and black spark lines
            for _ in range(5):
                angle = random.uniform(0, 2 * math.pi)
                length = random.randint(r + 5, r + 15)
                spx = int(start_pos[0] + math.cos(angle) * length)
                spy = int(start_pos[1] + math.sin(angle) * length)
                epx = int(start_pos[0] + math.cos(angle) * max(0, r - 6))
                epy = int(start_pos[1] + math.sin(angle) * max(0, r - 6))
                color = (255, 0, 0) if random.random() < 0.5 else (0, 0, 0)
                pygame.draw.line(screen, color, (spx, spy), (epx, epy), 2)
                
            pygame.display.flip()
            pygame.time.wait(40)
        
        # 2. Throwing it (entirely black energy ball with small orbiting black/red ki spheres)
        steps = 15
        for i in range(steps + 1):
            screen.blit(bg_snapshot, (0, 0))
            curr_x = start_pos[0] + (end_pos[0] - start_pos[0]) * (i / steps)
            curr_y = start_pos[1] + (end_pos[1] - start_pos[1]) * (i / steps)
            
            # Small orbiting black and red ki spheres (keys/ki)
            for j in range(3):
                angle = (i * 0.4) + (j * 2 * math.pi / 3)
                ox = int(curr_x + math.cos(angle) * 48)
                oy = int(curr_y + math.sin(angle) * 48)
                color = (255, 0, 0) if j % 2 == 0 else (10, 10, 10)
                pygame.draw.circle(screen, color, (ox, oy), 6)
                pygame.draw.circle(screen, (0, 0, 0) if color != (0,0,0) else (255, 0, 0), (ox, oy), 5, 1)
            
            # Black/red outer shield/glow
            pygame.draw.circle(screen, (0, 0, 0), (int(curr_x), int(curr_y)), 40)
            pygame.draw.circle(screen, (220, 0, 0), (int(curr_x), int(curr_y)), 37, 2)
            
            # Central black energy ball
            pygame.draw.circle(screen, (10, 10, 10), (int(curr_x), int(curr_y)), 32)
            pygame.draw.circle(screen, (0, 0, 0), (int(curr_x), int(curr_y)), 28, 1)
            pygame.draw.circle(screen, (20, 20, 20), (int(curr_x), int(curr_y)), 20)
            
            pygame.display.flip()
            pygame.time.wait(25)
 
        # 3. Massive Impact (expanding compact black and red shockwave, black core fading)
        for r in range(40, 160, 20):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            # Expand black/red shockwaves
            pygame.draw.circle(screen, (0, 0, 0), end_pos, r)
            pygame.draw.circle(screen, (255, 0, 0), end_pos, r + 6, 3)
            pygame.draw.circle(screen, (20, 20, 20), end_pos, max(0, r - 15)) # Central black core fading
            
            # Black and red debris lines
            for _ in range(8):
                angle = random.uniform(0, 2 * math.pi)
                length = random.randint(r, r + 20)
                ex = int(end_pos[0] + math.cos(angle) * length)
                ey = int(end_pos[1] + math.sin(angle) * length)
                color = (255, 0, 0) if random.random() < 0.5 else (0, 0, 0)
                pygame.draw.line(screen, color, end_pos, (ex, ey), 3)
                
            pygame.display.flip()
            pygame.time.wait(30)
        dmg = 115
    elif self.char['name'] == 'Vegeta':
        import math
        bg_snapshot = screen.copy()
        hand_pos = (self.rect.centerx + self.facing * 30, self.rect.centery - 10)
        
        # 1. Charge Final Flash (Yellow spheres / lightning at hands)
        for r in range(5, 80, 8):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (255, 220, 0), hand_pos, r + 5, 3)
            pygame.draw.circle(screen, (255, 255, 100), hand_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), hand_pos, r // 2)
            
            # Lightning/sparks
            for _ in range(4):
                angle = random.uniform(0, 2*math.pi)
                length = random.randint(r, r + 20)
                ex = int(hand_pos[0] + math.cos(angle) * length)
                ey = int(hand_pos[1] + math.sin(angle) * length)
                pygame.draw.line(screen, (255, 255, 200), hand_pos, (ex, ey), 2)
                
            pygame.display.flip()
            pygame.time.wait(35)
            
        # 2. Fire Final Flash (Yellow Beam)
        beam_y = self.rect.centery - 25
        for w in range(20, 110, 15):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            if self.facing == 1:
                beam_rect = pygame.Rect(hand_pos[0], beam_y - w//2, WIDTH - hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
            else:
                beam_rect = pygame.Rect(0, beam_y - w//2, hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
                
            # Draw yellow beam layers
            pygame.draw.rect(screen, (255, 200, 0), beam_rect)
            pygame.draw.rect(screen, (255, 235, 100), beam_rect.inflate(0, -w//3))
            pygame.draw.rect(screen, (255, 255, 220), beam_rect.inflate(0, -2*w//3))
            
            # Impact flare
            pygame.draw.circle(screen, (255, 235, 100), impact_pos, w + 20)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, w)
            
            # Screen shake
            shake_x = random.randint(-8, 8)
            shake_y = random.randint(-8, 8)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(25)
            
        # 3. Final Flash Explosion
        opponent.rect.x += self.facing * 100
        opponent.rect.x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.x))
        
        for r in range(50, 300, 30):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            pygame.draw.circle(screen, (255, 200, 0), impact_pos, r + 20)
            pygame.draw.circle(screen, (255, 235, 100), impact_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, r - 30)
            
            shake_x = random.randint(-12, 12)
            shake_y = random.randint(-12, 12)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(30)
            
        for _ in range(8):
            explosions.append(Explosion(impact_pos[0] + random.randint(-40, 40), impact_pos[1] + random.randint(-40, 40), (255, 220, 0)))
            
        dmg = 120
    elif self.char['name'] == 'Gohan':
        import math
        bg_snapshot = screen.copy()
        hand_pos = (self.rect.centerx + self.facing * 30, self.rect.centery - 10)
        
        # 1. Charge Special Beam Cannon
        for r in range(6, 90, 8):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            pygame.draw.circle(screen, (100, 0, 255), hand_pos, r + 8, 3)
            pygame.draw.circle(screen, (255, 255, 255), hand_pos, r)
            pygame.draw.circle(screen, (255, 200, 255), hand_pos, max(4, r - 8))
            for ring in range(3):
                orbit = (r + ring * 10) % 40
                orbit_x = hand_pos[0] + int(math.cos((r + ring * 15) / 12) * (r + 15))
                orbit_y = hand_pos[1] + int(math.sin((r + ring * 15) / 12) * (r + 10))
                pygame.draw.circle(screen, (255, 255, 255), (orbit_x, orbit_y), 6 + ring, 2)
                pygame.draw.circle(screen, (100, 0, 255), (orbit_x, orbit_y), 3 + ring)
            pygame.display.flip()
            pygame.time.wait(30)
        
        # 2. Fire Special Beam Cannon
        beam_y = self.rect.centery - 20
        for w in range(20, 140, 16):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            if self.facing == 1:
                beam_rect = pygame.Rect(hand_pos[0], beam_y - w//2, WIDTH - hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
            else:
                beam_rect = pygame.Rect(0, beam_y - w//2, hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
            
            pygame.draw.rect(screen, (100, 0, 255), beam_rect)
            pygame.draw.rect(screen, (180, 80, 255), beam_rect.inflate(0, -w//3))
            pygame.draw.rect(screen, (255, 255, 255), beam_rect.inflate(0, -2*w//3))
            for i in range(4):
                circle_x = beam_rect.left + 40 + i * 55
                circle_y = beam_rect.centery + int(math.sin((w + i * 20) / 10) * 18)
                pygame.draw.circle(screen, (255, 255, 255), (circle_x, circle_y), 10 + i, 2)
                pygame.draw.circle(screen, (100, 0, 255), (circle_x, circle_y), 6 + i)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, w // 2 + 10)
            pygame.display.flip()
            pygame.time.wait(20)
        
        # 3. Impact burst
        for r in range(25, 180, 25):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (100, 0, 255), impact_pos, r + 10)
            pygame.draw.circle(screen, (200, 120, 255), impact_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, max(5, r - 20))
            pygame.display.flip()
            pygame.time.wait(25)
        
        dmg = 125
    elif self.char['name'] == 'Fused Zamasu':
        import math
        bg_snapshot = screen.copy()
        hand_pos = (self.rect.centerx + self.facing * 18, self.rect.top - 35)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)

        # 1. Raise hand and form a huge orange divine bomb overhead.
        for r in range(12, 135, 12):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()

            shoulder = (self.rect.centerx + self.facing * 12, self.rect.y + 28)
            pygame.draw.line(screen, (205, 236, 205), shoulder, hand_pos, 8)
            pygame.draw.circle(screen, (255, 245, 210), hand_pos, 8)

            pygame.draw.circle(screen, (255, 90, 0), hand_pos, r + 10)
            pygame.draw.circle(screen, (255, 165, 0), hand_pos, r)
            pygame.draw.circle(screen, (255, 230, 100), hand_pos, max(4, r - 18))
            pygame.draw.circle(screen, (255, 255, 230), hand_pos, max(2, r // 3))
            for i in range(8):
                angle = (r / 10) + i * math.pi / 4
                ox = int(hand_pos[0] + math.cos(angle) * (r + 18))
                oy = int(hand_pos[1] + math.sin(angle) * (r + 18))
                pygame.draw.circle(screen, (255, 120, 0), (ox, oy), 4)

            pygame.display.flip()
            pygame.time.wait(35)

        # 2. Throw the bomb at the enemy.
        steps = 18
        for i in range(steps + 1):
            pygame.event.pump()
            t = i / steps
            curr_x = hand_pos[0] + (end_pos[0] - hand_pos[0]) * t
            arc = math.sin(t * math.pi) * 85
            curr_y = hand_pos[1] + (end_pos[1] - hand_pos[1]) * t - arc

            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            bomb_pos = (int(curr_x), int(curr_y))
            pygame.draw.circle(screen, (255, 80, 0), bomb_pos, 132)
            pygame.draw.circle(screen, (255, 150, 0), bomb_pos, 122)
            pygame.draw.circle(screen, (255, 225, 80), bomb_pos, 96)
            pygame.draw.circle(screen, (255, 255, 230), bomb_pos, 52)
            for j in range(10):
                angle = i * 0.45 + j * math.pi / 5
                ox = int(curr_x + math.cos(angle) * 145)
                oy = int(curr_y + math.sin(angle) * 145)
                pygame.draw.circle(screen, (255, 190, 40), (ox, oy), 5)
            pygame.display.flip()
            pygame.time.wait(25)

        # 3. Orange explosion on impact.
        for r in range(60, 360, 30):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (255, 90, 0), end_pos, r + 28)
            pygame.draw.circle(screen, (255, 170, 0), end_pos, r)
            pygame.draw.circle(screen, (255, 245, 160), end_pos, max(8, r - 42))
            pygame.draw.circle(screen, (255, 255, 255), end_pos, max(5, r // 4))
            shake_x = random.randint(-12, 12)
            shake_y = random.randint(-12, 12)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            pygame.display.flip()
            pygame.time.wait(28)

        for _ in range(10):
            explosions.append(Explosion(end_pos[0] + random.randint(-55, 55), end_pos[1] + random.randint(-55, 55), (255, 150, 0)))
        dmg = 125
    elif self.char['name'] == 'Goku Black':
        import math
        bg_snapshot = screen.copy()
        center = (opponent.rect.centerx, opponent.rect.centery - 20)

        for flash in range(5):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()

            aura_radius = 40 + flash * 18
            pygame.draw.circle(screen, (90, 0, 140), center, aura_radius + 16)
            pygame.draw.circle(screen, (220, 120, 255), center, aura_radius, 3)

            gb_x = center[0] - 70 + flash * 4
            gb_y = center[1] - 15 - flash * 2
            pygame.draw.circle(screen, (40, 0, 70), (gb_x, gb_y), 20)
            pygame.draw.rect(screen, (20, 0, 40), (gb_x - 14, gb_y + 8, 28, 44))
            pygame.draw.line(screen, (255, 255, 255), (gb_x - 24, gb_y + 30), (gb_x + 18, gb_y + 30), 2)

            z_x = center[0] + 70 - flash * 4
            z_y = center[1] - 15 + flash * 2
            pygame.draw.circle(screen, (40, 0, 70), (z_x, z_y), 22)
            pygame.draw.rect(screen, (20, 0, 40), (z_x - 15, z_y + 8, 30, 46))
            pygame.draw.line(screen, (255, 255, 255), (z_x - 20, z_y + 30), (z_x + 16, z_y + 30), 2)
            pygame.draw.line(screen, (255, 255, 255), (z_x, z_y - 12), (z_x + 10, z_y - 30), 3)
            pygame.draw.line(screen, (255, 255, 255), (z_x - 8, z_y - 12), (z_x - 16, z_y - 26), 2)
            pygame.draw.line(screen, (255, 255, 255), (z_x + 6, z_y + 6), (z_x + 24, z_y + 18), 2)
            pygame.draw.circle(screen, (255, 255, 255), (z_x + 8, z_y - 8), 4)
            pygame.draw.circle(screen, (255, 255, 255), (z_x + 2, z_y + 12), 3)
            pygame.draw.circle(screen, (255, 255, 255), (z_x - 10, z_y + 10), 3)

            pygame.display.flip()
            pygame.time.wait(35)

        for ring in range(7):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()

            for i in range(10):
                radius = 24 + ring * 18 + (i % 2) * 6
                points = []
                for angle in range(0, 360, 36):
                    rad = math.radians(angle)
                    wobble = 10 if angle % 72 == 0 else -8
                    points.append((center[0] + math.cos(rad) * (radius + wobble), center[1] + math.sin(rad) * (radius + wobble)))
                pygame.draw.polygon(screen, (130, 0, 220), points)
                pygame.draw.polygon(screen, (255, 255, 255), points, 2)

            pygame.draw.circle(screen, (255, 255, 255), center, 18 + ring * 4)
            pygame.draw.circle(screen, (150, 60, 255), center, 16 + ring * 4, 4)
            pygame.draw.circle(screen, (80, 0, 140), center, 12 + ring * 4)

            for _ in range(8):
                debris_x = center[0] + random.randint(-70, 70)
                debris_y = center[1] + random.randint(-70, 70)
                pygame.draw.circle(screen, (190, 90, 255), (debris_x, debris_y), 3)

            pygame.display.flip()
            pygame.time.wait(25)

        dmg = 70
    else:
        color = self.color
        if self.char['name'] == 'Goku Black': color = (200, 0, 200)
        elif self.char['name'] == 'Vegito': color = (0, 255, 255)
        elif self.char['name'] == 'Gohan': color = (100, 0, 255)
        effect_rect = pygame.Rect(opponent.rect.centerx-60, opponent.rect.centery-60, 120, 120)
        pygame.draw.ellipse(screen, color, effect_rect, 0)
        pygame.display.flip()
        pygame.time.wait(200)
        dmg = 25
        if self.char['name'] == 'Goku Black': dmg = 45
        elif self.char['name'] == 'Vegito': dmg = 60
        elif self.char['name'] == 'Gohan': dmg = 50
    
    opponent.take_damage(dmg * mult, 30)

def special2(self, opponent, explosions):
    screen = self.screen
    if self.char['name'] == 'Gogeta':
        self.gogeta_beam_barrage(opponent)
        return
    if self.is_defending: return
    if self.ki < 30: return
    ki_boost = self.ki / 30.0
    self.ki = 0
    self.set_state('attack', 20)
    mult = self.get_damage_mult() * ki_boost
    
    if self.char['name'] == 'Jiren':
        bg_snapshot = screen.copy()
        self.facing = 1 if opponent.rect.centerx >= self.rect.centerx else -1
        teleport_pos = (opponent.rect.centerx - self.facing * 65, opponent.rect.centery)
        self.rect.center = teleport_pos
        punch_pos = (self.rect.centerx + self.facing * 45, self.rect.centery - 8)
        for radius in range(12, 48, 6):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (255, 180, 40), punch_pos, radius + 10, 4)
            pygame.draw.circle(screen, (255, 245, 150), punch_pos, radius)
            pygame.draw.circle(screen, (255, 255, 255), punch_pos, radius // 2)
            pygame.display.flip()
            pygame.time.wait(25)
        opponent.take_damage(70 * mult, 35)
        explosions.append(Explosion(opponent.rect.centerx, opponent.rect.centery, (255, 150, 30)))
    elif self.char['name'] == 'Broly':
        bg_snapshot = screen.copy()
        # 1. Fire beam up
        for h in range(0, HEIGHT, 40):
            screen.blit(bg_snapshot, (0, 0))
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.centerx - 15, self.rect.top - h, 30, h))
            pygame.draw.rect(screen, (200, 255, 200), (self.rect.centerx - 5, self.rect.top - h, 10, h))
            pygame.display.flip()
            pygame.time.wait(20)
        
        # 2. Chaos Beam Rain (3 seconds)
        start_time = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start_time < 3000: # 3,000ms = 3s
            pygame.event.pump() # Keep window responsive
            screen.blit(bg_snapshot, (0, 0))
            
            # Draw the fighter in a charging/screaming pose
            self.draw()
            
            # Random vertical beams
            for _ in range(8):
                bx = random.randint(0, WIDTH)
                bw = random.randint(15, 60)
                pygame.draw.rect(screen, (0, 255, 0), (bx, 0, bw, HEIGHT))
                pygame.draw.rect(screen, (220, 255, 220), (bx + bw//4, 0, bw//2, HEIGHT))
                if random.random() < 0.3:
                    explosions.append(Explosion(bx + bw//2, random.randint(HEIGHT-200, HEIGHT), (0, 255, 0)))
            
            # Continuous chip damage (sums to 100 total base damage over 3s)
            opponent.take_damage(1.34 * mult, 2)
            # Update and draw explosions for chaos
            for e in explosions[:]:
                e.update()
                e.draw(screen)
                if e.timer <= 0: explosions.remove(e)
            
            pygame.display.flip()
            pygame.time.wait(40) # ~25 FPS for the animation
    elif self.char['name'] in ['Vegito', 'Goku Black', 'Fused Zamasu']:
        bg_snapshot = screen.copy()
        original_rect = self.rect.copy()
        teleport_pos = (opponent.rect.centerx - self.facing * 50, opponent.rect.centery - 10)
        hand_pos = (self.rect.centerx + self.facing * 25, self.rect.centery - 10)
        stab_end = (opponent.rect.centerx - self.facing * 18, opponent.rect.centery - 8)
        tip_pos = (stab_end[0] + self.facing * 95, stab_end[1] + 2)
        sword_color = (255, 220, 80) if self.char['name'] == 'Vegito' else (200, 150, 255)
        core_color = (255, 255, 255) if self.char['name'] == 'Vegito' else (240, 220, 255)

        for flash in range(4):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, core_color, teleport_pos, 18 + flash * 10)
            pygame.draw.circle(screen, sword_color, teleport_pos, 10 + flash * 8, 2)
            pygame.display.flip()
            pygame.time.wait(30)

        self.rect.center = teleport_pos
        hand_pos = (self.rect.centerx + self.facing * 24, self.rect.centery - 10)
        for step in range(9):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()

            progress = step / 5.0
            x = hand_pos[0] + (tip_pos[0] - hand_pos[0]) * progress
            y = hand_pos[1] + (tip_pos[1] - hand_pos[1]) * progress
            blade_tip = (int(x), int(y))
            blade_base_left = (hand_pos[0] + self.facing * 10, hand_pos[1] - 10)
            blade_base_right = (hand_pos[0] + self.facing * 10, hand_pos[1] + 10)
            blade_points = [blade_base_left, blade_base_right, blade_tip]

            pygame.draw.polygon(screen, core_color, blade_points)
            pygame.draw.polygon(screen, sword_color, blade_points, 2)
            pygame.draw.circle(screen, core_color, hand_pos, 10)
            pygame.draw.circle(screen, sword_color, hand_pos, 6)
            pygame.draw.circle(screen, core_color, blade_tip, 8)
            pygame.draw.circle(screen, sword_color, blade_tip, 4)
            pygame.display.flip()
            pygame.time.wait(30)

        for r in range(10, 110, 14):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.rect.center = teleport_pos
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, core_color, stab_end, r)
            pygame.draw.circle(screen, sword_color, stab_end, max(5, r - 12), 2)
            pygame.display.flip()
            pygame.time.wait(25)

        self.rect = original_rect
        dmg = 120 if self.char['name'] == 'Vegito' else 100
        opponent.take_damage(dmg * mult, 35)
    elif self.char['name'] == 'Goku':
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.centery)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)
        
        # 1. Charge up golden aura
        for r in range(10, 100, 10):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            # Add a golden background glow during charge
            glow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 215, 0, 30), start_pos, r * 1.5)
            screen.blit(glow_surf, (0, 0))
            self.draw()
            opponent.draw()
            # Draw charging golden circles around Goku
            for i in range(3):
                rad = r + i * 15
                pygame.draw.circle(screen, (255, 215, 0), start_pos, rad, 3)
                pygame.draw.circle(screen, (255, 69, 0), start_pos, rad + 4, 1)
            pygame.display.flip()
            pygame.time.wait(35)
            
        # 2. Golden Dragon Charge
        steps = 25
        import math
        trail = []
        
        # Spark/particle effects for the dragon
        class GoldSpark:
            def __init__(self, x, y):
                self.x = x
                self.y = y
                self.vx = random.uniform(-4, 4)
                self.vy = random.uniform(-4, 4)
                self.color = random.choice([(255, 215, 0), (255, 140, 0), (255, 69, 0)])
                self.radius = random.randint(3, 8)
                self.life = random.randint(10, 20)
            def update(self):
                self.x += self.vx
                self.y += self.vy
                self.life -= 1
            def draw(self, surf):
                if self.life > 0:
                    pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)
        
        sparks = []
        
        for step in range(steps + 1):
            pygame.event.pump()
            t = step / steps
            
            # Winding path (sine wave horizontal/vertical offsets depending on direction)
            hx = start_pos[0] + (end_pos[0] - start_pos[0]) * t
            # Winding height
            hy = start_pos[1] + (end_pos[1] - start_pos[1]) * t + math.sin(t * math.pi * 3) * 45
            
            trail.append((hx, hy))
            if len(trail) > 12:
                trail.pop(0)
            
            # Add new sparks near the head
            for _ in range(3):
                sparks.append(GoldSpark(hx + random.randint(-15, 15), hy + random.randint(-15, 15)))
            
            # Redraw scene
            screen.blit(bg_snapshot, (0, 0))
            
            # Make Goku lunge forward during the dragon fist
            goku_original_rect = self.rect.copy()
            self.rect.center = (int(hx), int(hy))
            
            opponent.draw()
            self.draw()
            
            # Restore Goku's rect
            self.rect = goku_original_rect
            
            # Update and draw sparks
            for sp in sparks[:]:
                sp.update()
                sp.draw(screen)
                if sp.life <= 0:
                    sparks.remove(sp)
            
            # Draw a readable golden dragon: serpentine body + mane + horns + snout.
            for idx, pt in enumerate(trail):
                factor = (idx + 1) / len(trail)
                x, y = int(pt[0]), int(pt[1])
                rad = int(10 + 14 * factor)

                # Orange glow outline, golden body, pale belly/scales.
                pygame.draw.circle(screen, (255, 105, 0), (x, y), rad + 7)
                pygame.draw.circle(screen, (255, 196, 0), (x, y), rad + 3)
                pygame.draw.circle(screen, (255, 236, 95), (x, y), rad)
                pygame.draw.arc(screen, (255, 255, 210), (x - rad, y - rad // 2, rad * 2, rad), 0, math.pi, 3)

                # Jagged red-orange dorsal mane/spines along the body.
                spine_dir = -1 if idx % 2 == 0 else 1
                pygame.draw.polygon(screen, (255, 90, 0), [
                    (x - self.facing * 4, y - rad),
                    (x - self.facing * 15, y - rad - 12 * spine_dir),
                    (x + self.facing * 7, y - rad + 2),
                ])

                # Tiny claws on mid/body segments.
                if 2 <= idx < len(trail) - 2 and idx % 3 == 0:
                    claw_x = x - self.facing * rad // 2
                    pygame.draw.line(screen, (255, 255, 210), (claw_x, y + rad // 2), (claw_x - self.facing * 12, y + rad), 3)
                    pygame.draw.line(screen, (255, 255, 210), (claw_x - self.facing * 5, y + rad // 2), (claw_x - self.facing * 16, y + rad - 3), 3)

                if idx == len(trail) - 1:
                    # Dragon head: long snout/mouth facing opponent.
                    snout = self.facing
                    head_r = rad + 8
                    nose_x = x + snout * 42
                    top_jaw = [(x, y - 18), (nose_x, y - 22), (nose_x + snout * 12, y - 8), (x + snout * 8, y)]
                    bot_jaw = [(x, y + 18), (nose_x, y + 22), (nose_x + snout * 12, y + 8), (x + snout * 8, y)]
                    pygame.draw.circle(screen, (255, 105, 0), (x, y), head_r + 7)
                    pygame.draw.circle(screen, (255, 215, 0), (x, y), head_r + 3)
                    pygame.draw.polygon(screen, (255, 105, 0), top_jaw)
                    pygame.draw.polygon(screen, (255, 105, 0), bot_jaw)
                    pygame.draw.polygon(screen, (255, 224, 30), top_jaw)
                    pygame.draw.polygon(screen, (255, 224, 30), bot_jaw)
                    pygame.draw.line(screen, (120, 45, 0), (x + snout * 10, y), (nose_x + snout * 10, y), 4)

                    # White teeth to make it read as an open dragon mouth.
                    for tooth in range(4):
                        tx = x + snout * (18 + tooth * 9)
                        pygame.draw.line(screen, (255, 255, 235), (tx, y - 10), (tx + snout * 3, y - 1), 3)
                        pygame.draw.line(screen, (255, 255, 235), (tx, y + 10), (tx + snout * 3, y + 1), 3)

                    # Backward horns and whiskers.
                    back = -snout
                    pygame.draw.line(screen, (255, 255, 210), (x - snout * 4, y - 14), (x + back * 36, y - 35), 6)
                    pygame.draw.line(screen, (255, 255, 210), (x - snout * 4, y + 14), (x + back * 36, y + 35), 6)
                    pygame.draw.line(screen, (255, 140, 0), (x - snout * 4, y - 14), (x + back * 36, y - 35), 2)
                    pygame.draw.line(screen, (255, 140, 0), (x - snout * 4, y + 14), (x + back * 36, y + 35), 2)
                    pygame.draw.line(screen, (255, 255, 180), (nose_x, y - 4), (nose_x + snout * 34, y - 20), 2)
                    pygame.draw.line(screen, (255, 255, 180), (nose_x, y + 4), (nose_x + snout * 34, y + 20), 2)

                    # Red eyes on the head.
                    eye_x = x + snout * 14
                    pygame.draw.circle(screen, (255, 0, 0), (eye_x, y - 9), 6)
                    pygame.draw.circle(screen, (255, 0, 0), (eye_x, y + 9), 6)
                    pygame.draw.circle(screen, (255, 255, 255), (eye_x + snout * 2, y - 9), 2)
                    pygame.draw.circle(screen, (255, 255, 255), (eye_x + snout * 2, y + 9), 2)
            
            # Screen shake during the dragon's flight
            shake_x = random.randint(-4, 4)
            shake_y = random.randint(-4, 4)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(25)
        
        # 3. Massive Dragon Fist Bite / Impact Explosion
        # Teleport Goku to the opponent's position
        self.rect.centerx = opponent.rect.centerx - self.facing * 70
        self.rect.x = max(0, min(WIDTH - PLAYER_SIZE, self.rect.x))
        
        # Apply knockback to opponent
        opponent.rect.x += self.facing * 120
        opponent.rect.x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.x))
        
        for r in range(40, 320, 20):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            # Golden & Red energy blast
            pygame.draw.circle(screen, (255, 215, 0), end_pos, r)
            pygame.draw.circle(screen, (255, 69, 0), end_pos, r + 15, 8)
            pygame.draw.circle(screen, (255, 0, 0), end_pos, r - 15, 4)
            
            # Multiple dragon teeth/claws lines radiating out to simulate "dragon fist" biting
            for angle in range(0, 360, 45):
                rad_angle = math.radians(angle)
                tx = end_pos[0] + math.cos(rad_angle) * (r * 0.8)
                ty = end_pos[1] + math.sin(rad_angle) * (r * 0.8)
                pygame.draw.line(screen, (255, 255, 200), end_pos, (int(tx), int(ty)), 4)
            
            # Screen shake (stronger at impact)
            shake_x = random.randint(-12, 12)
            shake_y = random.randint(-12, 12)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(30)
            
        # Add to explosions list
        for _ in range(8):
            explosions.append(Explosion(end_pos[0] + random.randint(-40, 40), end_pos[1] + random.randint(-40, 40), (255, 215, 0)))
            explosions.append(Explosion(end_pos[0] + random.randint(-40, 40), end_pos[1] + random.randint(-40, 40), (255, 0, 0)))

    elif (self.char['name'] == 'Vegeta' and
          TRANSFORMATIONS[self.trans_level]['name'] == 'Ultra Ego'):
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx + self.facing * 30, self.rect.centery - 10)
        end_pos = (opponent.rect.centerx, opponent.rect.centery)

        # Ultra Ego's E attack: charge and throw a purple Hakai bomb.
        for radius in range(10, 55, 8):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (70, 0, 110), start_pos, radius + 10)
            pygame.draw.circle(screen, (180, 40, 255), start_pos, radius, 3)
            pygame.draw.circle(screen, (15, 0, 25), start_pos, max(4, radius - 8))
            pygame.display.flip()
            pygame.time.wait(30)

        for step in range(1, 16):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            progress = step / 15
            bomb_pos = (
                int(start_pos[0] + (end_pos[0] - start_pos[0]) * progress),
                int(start_pos[1] + (end_pos[1] - start_pos[1]) * progress),
            )
            bomb_radius = 68 + step // 3
            pygame.draw.circle(screen, (90, 0, 140), bomb_pos, bomb_radius + 10)
            pygame.draw.circle(screen, (205, 55, 255), bomb_pos, bomb_radius, 3)
            pygame.draw.circle(screen, (10, 0, 18), bomb_pos, max(5, bomb_radius - 8))
            pygame.draw.circle(screen, (255, 180, 255), bomb_pos, 4)
            pygame.display.flip()
            pygame.time.wait(25)

        for radius in range(25, 150, 18):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (75, 0, 120), end_pos, radius + 14)
            pygame.draw.circle(screen, (205, 55, 255), end_pos, radius, 3)
            pygame.draw.circle(screen, (20, 0, 30), end_pos, max(8, radius - 18))
            pygame.display.flip()
            pygame.time.wait(25)

        for _ in range(10):
            explosions.append(Explosion(
                end_pos[0] + random.randint(-55, 55),
                end_pos[1] + random.randint(-55, 55),
                (180, 40, 255),
            ))
        opponent.take_damage(150 * mult, 40)

    elif self.char['name'] == 'Vegeta':
        bg_snapshot = screen.copy()
        hand_pos = (self.rect.centerx + self.facing * 30, self.rect.centery - 10)
        
        # 1. Charge up light green energy
        for r in range(5, 75, 7):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            pygame.draw.circle(screen, (50, 205, 50), hand_pos, r + 4, 2)
            pygame.draw.circle(screen, (144, 238, 144), hand_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), hand_pos, r // 2)
            pygame.display.flip()
            pygame.time.wait(30)
            
        # 2. Fire Final Shine Attack
        beam_y = self.rect.centery - 25
        for w in range(10, 80, 10):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            if self.facing == 1:
                beam_rect = pygame.Rect(hand_pos[0], beam_y - w//2, WIDTH - hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
            else:
                beam_rect = pygame.Rect(0, beam_y - w//2, hand_pos[0], w)
                impact_pos = (opponent.rect.centerx, opponent.rect.centery)
                
            pygame.draw.rect(screen, (50, 205, 50), beam_rect)
            pygame.draw.rect(screen, (144, 238, 144), beam_rect.inflate(0, -w//3))
            pygame.draw.rect(screen, (255, 255, 255), beam_rect.inflate(0, -2*w//3))
            
            pygame.draw.circle(screen, (144, 238, 144), impact_pos, w + 15)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, w)
            
            shake_x = random.randint(-6, 6)
            shake_y = random.randint(-6, 6)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(25)
            
        # 3. Final Shine Impact Blast
        opponent.rect.x += self.facing * 100
        opponent.rect.x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.x))
        
        for r in range(40, 280, 25):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            pygame.draw.circle(screen, (50, 205, 50), impact_pos, r + 15)
            pygame.draw.circle(screen, (144, 238, 144), impact_pos, r)
            pygame.draw.circle(screen, (255, 255, 255), impact_pos, r - 20)
            
            shake_x = random.randint(-10, 10)
            shake_y = random.randint(-10, 10)
            shake_surf = pygame.Surface((WIDTH, HEIGHT))
            shake_surf.blit(screen, (shake_x, shake_y))
            screen.blit(shake_surf, (0, 0))
            
            pygame.display.flip()
            pygame.time.wait(30)
            
        for _ in range(6):
            explosions.append(Explosion(impact_pos[0] + random.randint(-30, 30), impact_pos[1] + random.randint(-30, 30), (144, 238, 144)))
            
        dmg = 125
        opponent.take_damage(dmg * mult, 35)
    elif self.char['name'] == 'Jiren':
        bg_snapshot = screen.copy()
        start_pos = (self.rect.centerx, self.rect.centery)
        
        # Animate absorbing barrier
        for w in range(20, 180, 15):
            pygame.event.pump()
            screen.blit(bg_snapshot, (0, 0))
            self.draw()
            opponent.draw()
            
            barrier_surf = pygame.Surface((w*2, w*2), pygame.SRCALPHA)
            pygame.draw.circle(barrier_surf, (0, 255, 150, 80), (w, w), w)
            pygame.draw.circle(barrier_surf, (200, 255, 220, 180), (w, w), w, 4)
            screen.blit(barrier_surf, (start_pos[0] - w, start_pos[1] - w))
            
            # Check if opponent is inside barrier
            import math
            dx = opponent.rect.centerx - start_pos[0]
            dy = opponent.rect.centery - start_pos[1]
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < w + 40:
                opponent.take_damage(1.5 * mult, 2)
                opponent.ki = max(0, opponent.ki - 1.0)
                self.health = min(MAX_HEALTH, self.health + 1.2 * mult)
                self.ki = min(self.max_ki, self.ki + 0.8)
                pygame.draw.line(screen, (255, 255, 255), opponent.rect.center, start_pos, 3)
                
            pygame.display.flip()
            pygame.time.wait(40)
        
        opponent.rect.x += self.facing * 100
        opponent.rect.x = max(0, min(WIDTH - PLAYER_SIZE, opponent.rect.x))
        dmg = 15
        opponent.take_damage(dmg * mult, 20)
    else:
        self.health = min(MAX_HEALTH, self.health + 10 * mult)
        opponent.take_damage(10 * mult, 10)
