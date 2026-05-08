try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
import sys
import random
import os

# --- Game Setup ---
pygame.init()
WIDTH, HEIGHT = 1200, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Dragon Fighters')
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# --- Characters ---
CHARACTERS = [
    {'name': 'Goku', 'color': (255, 200, 0)},
    {'name': 'Vegeta', 'color': (0, 0, 200)},
    {'name': 'Goku Black', 'color': (150, 0, 150)},
    {'name': 'Majin Buu', 'color': (255, 100, 200)},
    {'name': 'Piccolo', 'color': (0, 200, 0)},
    {'name': 'Freeza', 'color': (245, 245, 255)},
    {'name': 'Broly', 'color': (255, 200, 150)},
    {'name': 'Vegito', 'color': (0, 0, 255)},
    {'name': 'Gohan', 'color': (150, 0, 255)},
    {'name': 'Gogeta', 'color': (255, 150, 0)},
    {'name': 'Baby', 'color': (180, 180, 255)}
]

TRANSFORMATIONS = [
    {'name': 'Base', 'hair': None, 'mult': 1.0},
    {'name': 'SSJ', 'hair': (255, 255, 0), 'mult': 1.8},
    {'name': 'SSJ2', 'hair': (255, 255, 150), 'mult': 2.5},
    {'name': 'SSJ3', 'hair': (255, 255, 0), 'mult': 3.5},
    {'name': 'SSJ4', 'hair': (50, 0, 0), 'mult': 5.0},
    {'name': 'God', 'hair': (255, 50, 50), 'mult': 7.0},
    {'name': 'Blue', 'hair': (50, 150, 255), 'mult': 10.0},
    {'name': 'Rose', 'hair': (255, 100, 255), 'mult': 12.0},
    {'name': 'SSJ3 Rose', 'hair': (255, 100, 255), 'mult': 15.0},
    {'name': 'Ultimate', 'hair': (20, 20, 20), 'mult': 11.0},
    {'name': 'Beast', 'hair': (220, 220, 235), 'mult': 16.0},
    {'name': 'Golden', 'hair': (255, 100, 0), 'mult': 11.0},
    {'name': 'Black', 'hair': (180, 0, 255), 'mult': 20.0},
    {'name': 'Super Baby 1', 'hair': None, 'mult': 12.0},
    {'name': 'Super Baby 2', 'hair': None, 'mult': 16.0},
    {'name': 'Golden Ape', 'hair': (255, 255, 0), 'mult': 25.0},
    {'name': 'Legendary Bizzar Mode', 'hair': (0, 255, 0), 'mult': 30.0},
]

PLAYER_SIZE = 80
PLAYER_SPEED = 8
FLY_SPEED = 6
JUMP_POWER = 18
GRAVITY = 1.2
MAX_HEALTH = 10000
KAMEHAMEHA_SPEED = 30
KAMEHAMEHA_SIZE = (60, 30)

class Explosion:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 5
        self.timer = 15

    def update(self):
        self.radius += 3
        self.timer -= 1

    def draw(self, screen):
        if self.timer > 0:
            alpha = max(0, self.timer * 15)
            s = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (self.radius, self.radius), self.radius)
            pygame.draw.circle(s, (255, 255, 255, alpha), (self.radius, self.radius), self.radius // 2)
            screen.blit(s, (self.x - self.radius, self.y - self.radius))

ANIM_STATES = {
    'idle': 2,
    'attack': 1,
    'damage': 1,
    'fusion': 2,
    'defense': 1,
    'charge': 2
}

# --- Character Class ---
class Fighter:
    def __init__(self, x, y, char, facing):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.char = char
        self.color = char['color']
        self.facing = facing  # 1 for right, -1 for left
        self.vel_y = 0
        self.on_ground = True
        self.is_flying = False
        self.is_defending = False
        self.is_charging = False
        self.health = MAX_HEALTH
        self.ki = 0
        self.max_ki = 100
        self.beam_timer = 0
        self.beam_width = 0
        self.beam_stopped = False
        self.is_super_beam = False
        self.cooldown = 0
        self.kick_cooldown = 0
        self.punch_cooldown = 0
        self.trans_level = 0
        self.is_vegito = False
        self.sprite_cache = {}
        self.up_press_count = 0
        self.up_press_timer = 0
        
        # Animation
        self.state = 'idle'
        self.frame = 0
        self.frame_timer = 0
        self.state_timer = 0
        
        self.load_sprites()

    def get_beam_rect(self):
        if self.beam_timer <= 0: return None
        beam_y = self.rect.centery - 20
        if self.facing == 1:
            w = min(self.beam_width, WIDTH - self.rect.centerx)
            return pygame.Rect(self.rect.centerx, beam_y, w, 40)
        else:
            w = min(self.beam_width, self.rect.centerx)
            return pygame.Rect(self.rect.centerx - w, beam_y, w, 40)

    def load_sprites(self):
        name = self.char['name'].lower().replace(' ', '_')
        for i, t in enumerate(TRANSFORMATIONS):
            t_name = t['name'].lower().replace(' ', '_')
            
            # Form accessibility logic
            allowed = False
            if t_name == 'base': 
                allowed = True
            elif self.char['name'] == 'Goku Black':
                allowed = t_name in ['rose', 'ssj3_rose']
            elif self.char['name'] == 'Gohan':
                allowed = t_name in ['ssj', 'ssj2', 'ultimate', 'beast']
            elif self.char['name'] == 'Freeza':
                allowed = t_name in ['golden', 'black']
            elif self.char['name'] == 'Baby':
                allowed = t_name in ['super_baby_1', 'super_baby_2', 'golden_ape']
            elif self.char['name'] == 'Broly':
                allowed = t_name in ['ssj', 'ssj2', 'legendary_bizzar_mode']
            elif self.char['name'] in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
                allowed = t_name in ['ssj', 'ssj2', 'ssj3', 'ssj4', 'god', 'blue']
            
            if not allowed: continue
            
            for state, frames in ANIM_STATES.items():
                for f in range(frames):
                    path = f"assets/{name}_{t_name}_{state}_{f}.png"
                    if os.path.exists(path):
                        img = pygame.image.load(path).convert_alpha()
                        self.sprite_cache[(t_name, state, f)] = img

    def get_damage_mult(self):
        mult = TRANSFORMATIONS[self.trans_level]['mult']
        if self.is_vegito:
            mult *= 2.5
        return mult

    def transform(self):
        # Helper to find transformation index by name
        def find_trans(name):
            for i, t in enumerate(TRANSFORMATIONS):
                if t['name'] == name: return i
            return 0

        if self.char['name'] == 'Goku Black':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('Rose')
            elif curr_name == 'Rose': self.trans_level = find_trans('SSJ3 Rose')
            self.health = min(MAX_HEALTH, self.health + 100)
        elif self.char['name'] == 'Gohan':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('SSJ')
            elif curr_name == 'SSJ': self.trans_level = find_trans('SSJ2')
            elif curr_name == 'SSJ2': self.trans_level = find_trans('Ultimate')
            elif curr_name == 'Ultimate': self.trans_level = find_trans('Beast')
            self.health = min(MAX_HEALTH, self.health + 100)
        elif self.char['name'] == 'Freeza':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': 
                self.trans_level = find_trans('Golden')
                self.color = (255, 215, 0) # Skin: Gold
            elif curr_name == 'Golden': 
                self.trans_level = find_trans('Black')
                self.color = (40, 40, 40) # Skin: Black
            self.health = min(MAX_HEALTH, self.health + 150)
        elif self.char['name'] == 'Baby':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('Super Baby 1')
            elif curr_name == 'Super Baby 1': self.trans_level = find_trans('Super Baby 2')
            elif curr_name == 'Super Baby 2': self.trans_level = find_trans('Golden Ape')
            self.health = min(MAX_HEALTH, self.health + 150)
        elif self.char['name'] == 'Broly':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('SSJ')
            elif curr_name == 'SSJ': self.trans_level = find_trans('SSJ2')
            elif curr_name == 'SSJ2': self.trans_level = find_trans('Legendary Bizzar Mode')
            self.health = min(MAX_HEALTH, self.health + 200)
        elif self.char['name'] in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
            if self.trans_level < 6: # Up to Blue
                self.trans_level += 1
                self.health = min(MAX_HEALTH, self.health + 50)

    def fuse(self, fusion_type='vegito'):
        if self.char['name'] in ['Goku', 'Vegeta'] and not self.is_vegito:
            if fusion_type == 'vegito':
                self.char = CHARACTERS[7] # Vegito
            else:
                self.char = CHARACTERS[9] # Gogeta
            self.is_vegito = True
            self.color = self.char['color']
            self.health = MAX_HEALTH
            self.sprite_cache = {}
            self.load_sprites()
            self.set_state('fusion', 60)

    def set_state(self, state, duration=0):
        if self.state in ['damage', 'fusion'] and self.state_timer > 0:
            if state not in ['damage', 'fusion']:
                return
        if self.state == 'defense' and state not in ['damage', 'fusion', 'idle']:
            return
        self.state = state
        self.state_timer = duration
        self.frame = 0
        self.frame_timer = 0

    def take_damage(self, amount, state_duration):
        if self.is_defending:
            amount *= 0.3
            if self.state != 'defense':
                self.set_state('defense', 5)
        else:
            self.set_state('damage', state_duration)
        self.health -= amount

    def charge(self):
        if self.on_ground:
            self.set_state('charge', 2)
            self.ki = min(self.max_ki, self.ki + 0.8)

    def toggle_fly(self):
        self.is_flying = not self.is_flying
        if not self.is_flying:
            self.vel_y = 0

    def draw(self):
        t_name = TRANSFORMATIONS[self.trans_level]['name'].lower().replace(' ', '_')
        sprite = self.sprite_cache.get((t_name, self.state, self.frame))
        if not sprite: sprite = self.sprite_cache.get((t_name, 'idle', 0))
        if not sprite: sprite = self.sprite_cache.get(('base', 'idle', 0))
        
        if sprite:
            if self.facing == -1:
                sprite = pygame.transform.flip(sprite, True, False)
            screen.blit(sprite, self.rect)
        else:
            pygame.draw.rect(screen, self.color, self.rect)
        
        if self.trans_level > 0 or self.is_charging:
            h_color = TRANSFORMATIONS[self.trans_level]['hair']
            if not h_color: h_color = (255, 255, 255)
            aura_count = 5 if self.is_charging else 3
            for i in range(aura_count):
                offset = (pygame.time.get_ticks() // 100 + i * 5) % 15
                if self.is_charging: offset += random.randint(0, 10)
                aura_rect = self.rect.inflate(10 + offset, 10 + offset)
                aura_surf = pygame.Surface((aura_rect.width, aura_rect.height), pygame.SRCALPHA)
                alpha = 150 - offset * 8
                if self.is_charging: alpha = min(255, alpha + 50)
                pygame.draw.ellipse(aura_surf, (*h_color, alpha), (0,0, aura_rect.width, aura_rect.height), 2)
                screen.blit(aura_surf, (aura_rect.x, aura_rect.y))

        display_name = self.char['name']
        if self.trans_level > 0:
            display_name += f" {TRANSFORMATIONS[self.trans_level]['name']}"
        name_text = font.render(display_name, True, (255,255,255))
        screen.blit(name_text, (self.rect.x, self.rect.y - 28))
        
        beam_rect = self.get_beam_rect()
        if beam_rect:
            color = (0, 200, 255)
            core_color = (255, 255, 255)
            if self.char['name'] == 'Goku Black': 
                color = (150, 0, 150)
                core_color = (255, 200, 255)
            elif self.char['name'] == 'Gohan':
                color = (100, 0, 255)
                core_color = (230, 200, 255)
            elif self.char['name'] == 'Freeza':
                t_name = TRANSFORMATIONS[self.trans_level]['name']
                if t_name == 'Golden':
                    color = (255, 150, 0)
                    core_color = (255, 255, 200)
                elif t_name == 'Black':
                    color = (30, 30, 30)
                    core_color = (100, 0, 100)
            elif self.char['name'] == 'Broly':
                color = (0, 255, 0)
                core_color = (200, 255, 200)
            
            pulse = (pygame.time.get_ticks() // 20) % 15
            if self.facing == 1:
                head_pos = (beam_rect.right, beam_rect.centery)
            else:
                head_pos = (beam_rect.left, beam_rect.centery)
            
            pygame.draw.rect(screen, color, beam_rect.inflate(0, pulse))
            pygame.draw.rect(screen, core_color, beam_rect.inflate(0, -15))
            pygame.draw.circle(screen, color, head_pos, 30 + pulse)
            pygame.draw.circle(screen, core_color, head_pos, 15 + pulse // 2)
            pygame.draw.rect(screen, (255, 255, 255), beam_rect.inflate(0, pulse//2), 1)

    def move(self, dx):
        if self.is_defending: return
        self.rect.x += dx * self.facing
        self.rect.x = max(0, min(WIDTH - PLAYER_SIZE, self.rect.x))

    def fly(self, dy):
        if self.is_flying and not self.is_defending:
            self.rect.y += dy
            self.rect.y = max(0, min(HEIGHT - PLAYER_SIZE, self.rect.y))

    def jump(self):
        if self.on_ground and not self.is_flying and not self.is_defending:
            self.vel_y = -JUMP_POWER
            self.on_ground = False

    def update(self):
        if not self.is_flying:
            self.rect.y += self.vel_y
            self.vel_y += GRAVITY
            if self.rect.y >= HEIGHT - PLAYER_SIZE:
                self.rect.y = HEIGHT - PLAYER_SIZE
                self.vel_y = 0
                self.on_ground = True
        else:
            self.on_ground = False
            
        if self.is_defending:
            if self.state != 'defense':
                self.set_state('defense', 2)
            else:
                self.state_timer = 2
        
        self.frame_timer += 1
        if self.frame_timer >= 10:
            self.frame_timer = 0
            max_frames = ANIM_STATES.get(self.state, 1)
            self.frame = (self.frame + 1) % max_frames
            
        if self.state_timer > 0:
            self.state_timer -= 1
            if self.state_timer == 0:
                self.state = 'idle'
                self.frame = 0

        if self.up_press_timer > 0:
            self.up_press_timer -= 1
        else:
            self.up_press_count = 0

        if self.beam_timer > 0:
            self.beam_timer -= 1
            if not self.beam_stopped:
                self.beam_width += KAMEHAMEHA_SPEED
        else:
            self.beam_width = 0
            self.beam_stopped = False
            self.is_super_beam = False

        if self.cooldown > 0: self.cooldown -= 1
        if self.kick_cooldown > 0: self.kick_cooldown -= 1
        if self.punch_cooldown > 0: self.punch_cooldown -= 1

    def punch(self, opponent):
        if self.is_defending: return
        mult = self.get_damage_mult()
        if self.punch_cooldown == 0:
            self.set_state('attack', 15)
            if self.rect.colliderect(opponent.rect):
                dmg = 8
                if self.char['name'] == 'Goku': dmg = 10
                elif self.char['name'] == 'Vegeta': dmg = 12
                elif self.char['name'] == 'Goku Black': dmg = 15
                elif self.char['name'] == 'Vegito': dmg = 18
                elif self.char['name'] == 'Gohan': dmg = 13
                opponent.take_damage(dmg * mult, 10)
                if self.char['name'] == 'Majin Buu': self.health = min(MAX_HEALTH, self.health + 4)
            self.punch_cooldown = 20

    def kick(self, opponent):
        if self.is_defending: return
        mult = self.get_damage_mult()
        if self.kick_cooldown == 0:
            self.set_state('attack', 20)
            if self.rect.colliderect(opponent.rect):
                dmg = 12
                if self.char['name'] == 'Goku': dmg = 14
                elif self.char['name'] == 'Vegeta': dmg = 10; self.kick_cooldown = 10
                elif self.char['name'] == 'Goku Black': dmg = 16
                elif self.char['name'] == 'Vegito': dmg = 22
                elif self.char['name'] == 'Gohan': dmg = 15
                opponent.take_damage(dmg * mult, 15)
            self.kick_cooldown = 30

    def kamehameha(self):
        if self.is_defending: return
        if self.cooldown == 0 and self.ki >= 10:
            self.set_state('attack', 30)
            self.beam_timer = 40
            self.beam_width = 0
            self.beam_stopped = False
            self.cooldown = 70
            if self.char['name'] == 'Goku': self.cooldown = 60
            elif self.char['name'] == 'Vegito': self.cooldown = 50
            self.current_ki_mult = 1.0 + (self.ki / 100.0) 
            self.ki = max(0, self.ki - 10)

    def super_kamehameha(self):
        if self.is_defending: return
        # Super Kamehameha requires Gogeta/Vegito and more Ki
        is_fused = self.char['name'] in ['Vegito', 'Gogeta']
        if self.cooldown == 0 and self.ki >= 30 and is_fused:
            self.set_state('attack', 60)
            self.beam_timer = 80
            self.beam_width = 0
            self.beam_stopped = False
            self.is_super_beam = True
            self.cooldown = 100
            self.current_ki_mult = 2.0 + (self.ki / 50.0)
            self.ki = max(0, self.ki - 30)

    def kamehameha_hit(self, opponent, explosions):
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
            if self.char['name'] == 'Vegeta': dmg = 35
            elif self.char['name'] == 'Goku Black': dmg = 45
            elif self.char['name'] == 'Vegito': dmg = 60
            elif self.char['name'] == 'Gohan': dmg = 50
        
        opponent.take_damage(dmg * mult, 30)

    def special2(self, opponent, explosions):
        if self.is_defending: return
        if self.ki < 30: return
        ki_boost = self.ki / 30.0
        self.ki = 0
        self.set_state('attack', 20)
        mult = self.get_damage_mult() * ki_boost
        
        if self.char['name'] == 'Broly':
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
        else:
            self.health = min(MAX_HEALTH, self.health + 10 * mult)
            opponent.take_damage(10 * mult, 10)

def draw_health_bar(x, y, health, color):
    pygame.draw.rect(screen, (200,0,0), (x, y, 200, 20))
    pygame.draw.rect(screen, color, (x, y, max(0, int(200*health/MAX_HEALTH)), 20))
    pygame.draw.rect(screen, (255,255,255), (x, y, 200, 20), 2)

def draw_ki_bar(x, y, ki):
    pygame.draw.rect(screen, (50, 50, 50), (x, y, 150, 10))
    pygame.draw.rect(screen, (0, 255, 255), (x, y, int(150 * ki / 100), 10))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, 150, 10), 1)

def char_select_menu(title_text='CHOOSE YOUR FIGHTER'):
    selected = 0
    selectable_chars = CHARACTERS
    menu_animations = []
    for char in selectable_chars:
        name = char['name'].lower().replace(' ', '_')
        frames = []
        for f in range(ANIM_STATES['idle']):
            path = f"assets/{name}_base_idle_{f}.png"
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
            else:
                img = pygame.Surface((80, 80))
                img.fill(char['color'])
            frames.append(img)
        menu_animations.append(frames)
    cols = len(selectable_chars)
    cell_size = 100
    start_x = WIDTH // 2 - (cols * cell_size) // 2
    while True:
        screen.fill((30, 30, 30))
        current_frame = (pygame.time.get_ticks() // 300) % ANIM_STATES['idle']
        title = font.render(title_text, True, (255, 255, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))
        for i, char in enumerate(selectable_chars):
            x = start_x + i * cell_size
            y = 150
            if i == selected:
                pygame.draw.rect(screen, (255, 255, 255), (x-5, y-5, 90, 90), 4)
            char_frames = menu_animations[i]
            screen.blit(char_frames[current_frame], (x, y))
        selected_char = selectable_chars[selected]
        selected_frames = menu_animations[selected]
        selected_img = selected_frames[current_frame]
        preview_img = pygame.transform.scale(selected_img, (160, 160))
        screen.blit(preview_img, (WIDTH // 2 - 80, 300))
        name_text = font.render(selected_char['name'].upper(), True, (255, 255, 255))
        screen.blit(name_text, (WIDTH // 2 - name_text.get_width() // 2, 480))
        msg = font.render('Use Arrows and ENTER', True, (150, 150, 150))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT - 40))
        pygame.display.flip()
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT: selected = (selected - 1) % len(selectable_chars)
                elif event.key == pygame.K_RIGHT: selected = (selected + 1) % len(selectable_chars)
                elif event.key == pygame.K_RETURN: return selected

def main():
    player_idx = char_select_menu('CHOOSE YOUR CHARACTER')
    ai_idx = char_select_menu('CHOOSE YOUR OPPONENT')
    player = Fighter(100, HEIGHT-PLAYER_SIZE, CHARACTERS[player_idx], 1)
    ai = Fighter(WIDTH-180, HEIGHT-PLAYER_SIZE, CHARACTERS[ai_idx], -1)
    ai_timer = 0
    winner = None
    explosions = []
    clashing = False
    clash_count_player = 0
    clash_count_ai = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if clashing:
                    if event.key == pygame.K_x:
                        clash_count_player += 1
                else:
                    if event.key == pygame.K_w: player.transform()
                    if event.key == pygame.K_a: player.fuse('vegito')
                    if event.key == pygame.K_r: player.fuse('gogeta')
                    if event.key == pygame.K_s and keys[pygame.K_x]: player.super_kamehameha()
                    if event.key == pygame.K_SPACE: player.jump()
                    if event.key == pygame.K_UP:
                        player.up_press_count += 1
                        if player.up_press_count == 2 and player.up_press_timer > 0:
                            player.toggle_fly(); player.up_press_count = 0
                        player.up_press_timer = 20
        keys = pygame.key.get_pressed()
        if not clashing:
            player.is_defending = keys[pygame.K_z]
            player.is_charging = keys[pygame.K_c]
            if player.is_charging: player.charge()
            if not player.is_defending and not player.is_charging:
                if keys[pygame.K_LEFT]: player.facing = -1; player.move(PLAYER_SPEED)
                if keys[pygame.K_RIGHT]: player.facing = 1; player.move(PLAYER_SPEED)
                if keys[pygame.K_UP] and player.is_flying: player.fly(-FLY_SPEED)
                if keys[pygame.K_DOWN] and player.is_flying: player.fly(FLY_SPEED)
                if keys[pygame.K_k]: player.kick(ai)
                if keys[pygame.K_f]: player.punch(ai)
                if keys[pygame.K_d]: player.kamehameha()
                if keys[pygame.K_q]: player.special1(ai, explosions)
                if keys[pygame.K_e]: player.special2(ai, explosions)
        
        if not clashing:
            if ai_timer == 0:
                ai_action = random.choice(['move_left', 'move_right', 'jump', 'punch', 'kick', 'kamehameha', 'super_kamehameha', 'special1', 'special2', 'transform', 'idle', 'toggle_fly', 'defend', 'charge'])
                if ai_action == 'move_left': ai.facing = -1; ai.move(PLAYER_SPEED); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'move_right': ai.facing = 1; ai.move(PLAYER_SPEED); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'jump': ai.jump(); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'punch': ai.punch(player); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'kick': ai.kick(player); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'kamehameha': ai.kamehameha(); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'super_kamehameha': ai.super_kamehameha(); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'special1': ai.special1(player, explosions); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'special2': ai.special2(player, explosions); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'transform': ai.transform(); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'toggle_fly': ai.toggle_fly(); ai.is_defending = False; ai.is_charging = False
                elif ai_action == 'defend': ai.is_defending = True; ai.is_charging = False
                elif ai_action == 'charge': ai.is_defending = False; ai.is_charging = True
                ai_timer = random.randint(10, 25)
            else: ai_timer -= 1
            if ai.is_charging: ai.charge()
            if ai.is_flying:
                if ai.rect.centery > player.rect.centery + 20: ai.fly(-FLY_SPEED)
                elif ai.rect.centery < player.rect.centery - 20: ai.fly(FLY_SPEED)
        else:
            # AI mashing logic
            if random.random() < 0.08: # adjust AI difficulty here
                clash_count_ai += 1
            
            if clash_count_player >= 30:
                ai.take_damage(200, 60)
                clashing = False
                clash_count_player = 0
                clash_count_ai = 0
                player.beam_timer = 0
                ai.beam_timer = 0
                explosions.append(Explosion(ai.rect.centerx, ai.rect.centery, player.color))
            elif clash_count_ai >= 30:
                player.take_damage(200, 60)
                clashing = False
                clash_count_player = 0
                clash_count_ai = 0
                player.beam_timer = 0
                ai.beam_timer = 0
                explosions.append(Explosion(player.rect.centerx, player.rect.centery, ai.color))

        player.update()
        ai.update()
        player.kamehameha_hit(ai, explosions)
        ai.kamehameha_hit(player, explosions)
        p_beam = player.get_beam_rect()
        ai_beam = ai.get_beam_rect()
        if p_beam and ai_beam and p_beam.colliderect(ai_beam):
            if player.is_super_beam and ai.is_super_beam:
                clashing = True
            player.beam_stopped = True; ai.beam_stopped = True
            contact_x = (p_beam.right if player.facing == 1 else p_beam.left + ai_beam.left if ai.facing == 1 else ai_beam.right) // 2
            explosions.append(Explosion(contact_x, p_beam.centery, (255, 255, 255)))
        for e in explosions[:]:
            e.update()
            if e.timer <= 0: explosions.remove(e)
        screen.fill((150, 150, 150))
        player.draw(); ai.draw()
        for e in explosions: e.draw(screen)
        draw_health_bar(50, 30, player.health, player.color)
        draw_health_bar(WIDTH-250, 30, ai.health, ai.color)
        draw_ki_bar(50, 55, player.ki)
        draw_ki_bar(WIDTH-200, 55, ai.ki)
        
        if clashing:
            clash_text = font.render('BEAM CLASH! MASH X!!!', True, (255, 0, 0))
            screen.blit(clash_text, (WIDTH//2 - clash_text.get_width()//2, HEIGHT//2 - 100))
            p_count_text = font.render(f'VOCÊ: {clash_count_player}/30', True, (255, 255, 255))
            ai_count_text = font.render(f'IA: {clash_count_ai}/30', True, (255, 255, 255))
            screen.blit(p_count_text, (WIDTH//2 - 200, HEIGHT//2 - 50))
            screen.blit(ai_count_text, (WIDTH//2 + 50, HEIGHT//2 - 50))
            # Draw a tug-of-war bar
            pygame.draw.rect(screen, (50, 50, 50), (WIDTH//2 - 150, HEIGHT//2, 300, 20))
            progress = (clash_count_player - clash_count_ai + 30) / 60.0
            progress = max(0, min(1, progress))
            pygame.draw.rect(screen, (0, 255, 0), (WIDTH//2 - 150, HEIGHT//2, int(300 * progress), 20))
            pygame.draw.rect(screen, (255, 255, 255), (WIDTH//2 - 150, HEIGHT//2, 300, 20), 2)

        screen.blit(font.render('VOCÊ', True, (255,255,255)), (50, 5))
        screen.blit(font.render('IA', True, (255,255,255)), (WIDTH-250, 5))
        instr = font.render('W: Transf | A: Fuse | SPACE: Jump | UPx2: Fly | Z: Block | C: Charge', True, (50,50,50))
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 10))
        instr2 = font.render('F: Punch | K: Kick | D: Kamehameha | X+S: Super Beam | Q/E: Special', True, (50,50,50))
        screen.blit(instr2, (WIDTH//2 - instr2.get_width()//2, 40))
        if player.health <= 0: winner = 'IA'
        if ai.health <= 0: winner = 'VOCÊ'
        if winner:
            over_text = font.render(f'{winner} venceu!', True, (255,255,0))
            screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 30))
            pygame.display.flip(); pygame.time.wait(2500)
            return main()
        pygame.display.flip(); clock.tick(60)

if __name__ == '__main__':
    main()
