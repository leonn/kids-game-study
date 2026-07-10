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
    {'name': 'Fused Zamasu', 'color': (210, 235, 210)},
    {'name': 'Piccolo', 'color': (0, 200, 0)},
    {'name': 'Freeza', 'color': (245, 245, 255)},
    {'name': 'Broly', 'color': (255, 200, 150)},
    {'name': 'Vegito', 'color': (0, 0, 255)},
    {'name': 'Gohan', 'color': (150, 0, 255)},
    {'name': 'Gogeta', 'color': (255, 150, 0)},
    {'name': 'Baby', 'color': (180, 180, 255)},
    {'name': 'Super 17', 'color': (30, 80, 80)}
]

TRANSFORMATIONS = [
    {'name': 'Base', 'hair': None, 'mult': 1.0},
    {'name': 'SSJ', 'hair': (255, 255, 0), 'mult': 1.25},
    {'name': 'SSJ2', 'hair': (255, 255, 150), 'mult': 1.5},
    {'name': 'SSJ3', 'hair': (255, 255, 0), 'mult': 1.8},
    {'name': 'SSJ4', 'hair': (50, 0, 0), 'mult': 2.1},
    {'name': 'God', 'hair': (255, 50, 50), 'mult': 2.4},
    {'name': 'Blue', 'hair': (50, 150, 255), 'mult': 2.7},
    {'name': 'Rose', 'hair': (255, 100, 255), 'mult': 2.8},
    {'name': 'SSJ3 Rose', 'hair': (255, 100, 255), 'mult': 3.2},
    {'name': 'Zamasu Damaged', 'hair': (255, 160, 255), 'mult': 2.8},
    {'name': 'Huge Zamasu', 'hair': (255, 210, 255), 'mult': 3.2},
    {'name': 'Ultimate', 'hair': (20, 20, 20), 'mult': 2.6},
    {'name': 'Beast', 'hair': (220, 220, 235), 'mult': 3.3},
    {'name': 'Golden', 'hair': (255, 100, 0), 'mult': 2.6},
    {'name': 'Black', 'hair': (180, 0, 255), 'mult': 3.5},
    {'name': 'Super Baby 1', 'hair': None, 'mult': 2.5},
    {'name': 'Super Baby 2', 'hair': None, 'mult': 3.1},
    {'name': 'Golden Ape', 'hair': (255, 255, 0), 'mult': 3.6},
    {'name': 'Orange Piccolo', 'hair': (255, 120, 0), 'mult': 2.8},
    {'name': 'Huge Orange Piccolo', 'hair': (255, 90, 0), 'mult': 3.4},
    {'name': 'Legendary Bizzar Mode', 'hair': (0, 255, 0), 'mult': 4.0},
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
    'charge': 2,
    'kamehameha': 12,
    'teleport': 3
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
        self.teleport_target = None
        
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

    def is_base_goku_kamehameha(self):
        return self.char['name'] == 'Goku' and TRANSFORMATIONS[self.trans_level]['name'] == 'Base'

    def get_base_goku_kamehameha_hit_rect(self):
        if not self.is_base_goku_kamehameha() or self.state != 'kamehameha' or self.frame != 11:
            return None

        sprite = self.sprite_cache.get(('base', 'kamehameha', self.frame))
        if not sprite:
            return None

        scale = 1.45
        sprite_w = max(1, int(sprite.get_width() * scale))
        sprite_h = max(1, int(sprite.get_height() * scale))
        if self.facing == -1:
            x = self.rect.centerx - sprite_w + 50
        else:
            x = self.rect.centerx - 50
        y = self.rect.bottom - sprite_h
        return pygame.Rect(x, y, sprite_w, sprite_h)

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
            elif self.char['name'] == 'Fused Zamasu':
                allowed = t_name in ['zamasu_damaged', 'huge_zamasu']
            elif self.char['name'] == 'Gohan':
                allowed = t_name in ['ssj', 'ssj2', 'ultimate', 'beast']
            elif self.char['name'] == 'Freeza':
                allowed = t_name in ['golden', 'black']
            elif self.char['name'] == 'Baby':
                allowed = t_name in ['super_baby_1', 'super_baby_2', 'golden_ape']
            elif self.char['name'] == 'Broly':
                allowed = t_name in ['ssj', 'ssj2', 'legendary_bizzar_mode']
            elif self.char['name'] == 'Piccolo':
                allowed = t_name in ['orange_piccolo', 'huge_orange_piccolo']
            elif self.char['name'] in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
                allowed = t_name in ['ssj', 'ssj2', 'ssj3', 'ssj4', 'god', 'blue']
            elif self.char['name'] == 'Super 17':
                allowed = t_name in ['golden', 'black']
            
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
            mult *= 1.25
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
        elif self.char['name'] == 'Fused Zamasu':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('Zamasu Damaged')
            elif curr_name == 'Zamasu Damaged': self.trans_level = find_trans('Huge Zamasu')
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
        elif self.char['name'] == 'Piccolo':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('Orange Piccolo')
            elif curr_name == 'Orange Piccolo': self.trans_level = find_trans('Huge Orange Piccolo')
            self.health = min(MAX_HEALTH, self.health + 180)
        elif self.char['name'] == 'Super 17':
            curr_name = TRANSFORMATIONS[self.trans_level]['name']
            if curr_name == 'Base': self.trans_level = find_trans('Golden')
            elif curr_name == 'Golden': self.trans_level = find_trans('Black')
            self.health = min(MAX_HEALTH, self.health + 120)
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
        if self.state in ['damage', 'fusion', 'teleport'] and self.state_timer > 0:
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
            if self.state == 'kamehameha' and self.char['name'] == 'Goku' and t_name == 'base':
                scale = 1.45
                sprite_w = max(1, int(sprite.get_width() * scale))
                sprite_h = max(1, int(sprite.get_height() * scale))
                sprite = pygame.transform.scale(sprite, (sprite_w, sprite_h))
                if self.facing == -1:
                    sprite = pygame.transform.flip(sprite, True, False)
                    x = self.rect.centerx - sprite_w + 50
                else:
                    x = self.rect.centerx - 50
                y = self.rect.bottom - sprite_h
                screen.blit(sprite, (x, y))
            else:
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
            t_name = TRANSFORMATIONS[self.trans_level]['name']
            if self.char['name'] == 'Super 17':
                if t_name == 'Golden': t_name = 'Energy Absorbed'
                elif t_name == 'Black': t_name = 'Full Power'
            if self.char['name'] == 'Fused Zamasu' and t_name in ['Zamasu Damaged', 'Huge Zamasu']:
                display_name = t_name
            else:
                display_name += f" {t_name}"
        name_text = font.render(display_name, True, (255,255,255))
        screen.blit(name_text, (self.rect.x, self.rect.y - 28))
        
        show_old_beam = not (self.state == 'kamehameha' and self.char['name'] == 'Goku' and t_name == 'base')
        beam_rect = self.get_beam_rect() if show_old_beam else None
        if beam_rect:
            color = (0, 200, 255)
            core_color = (255, 255, 255)
            if self.char['name'] in ['Goku Black', 'Fused Zamasu']:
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
        frame_delay = 5 if self.state in ['kamehameha', 'teleport'] else 10
        if self.frame_timer >= frame_delay:
            self.frame_timer = 0
            max_frames = ANIM_STATES.get(self.state, 1)
            if self.state == 'teleport':
                self.frame = min(self.frame + 1, max_frames - 1)
                if self.frame == max_frames - 1 and self.teleport_target:
                    self.rect.topleft = self.teleport_target
                    self.teleport_target = None
            else:
                self.frame = (self.frame + 1) % max_frames
            
        if self.state_timer > 0:
            self.state_timer -= 1
            if self.state_timer == 0:
                self.state = 'idle'
                self.frame = 0
                self.teleport_target = None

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
            is_base_goku = self.is_base_goku_kamehameha()
            if is_base_goku:
                self.set_state('kamehameha', 360)
            else:
                self.set_state('attack', 30)
            self.beam_timer = 360 if is_base_goku else 40
            self.beam_width = 0
            self.beam_stopped = False
            self.cooldown = 70
            if self.char['name'] == 'Goku': self.cooldown = 360 if is_base_goku else 60
            elif self.char['name'] == 'Vegito': self.cooldown = 50
            self.current_ki_mult = 1.0 + (self.ki / 100.0) 
            self.ki = max(0, self.ki - 10)

    def t_attack(self, opponent, explosions):
        if self.is_defending: return
        if not self.is_base_goku_kamehameha(): return
        if self.cooldown == 0 and self.ki >= 5:
            self.set_state('teleport', ANIM_STATES['teleport'] * 5)
            self.facing = -opponent.facing
            target_x = opponent.rect.x - self.facing * (PLAYER_SIZE + 20)
            target_x = max(0, min(WIDTH - PLAYER_SIZE, target_x))
            target_y = max(0, min(HEIGHT - PLAYER_SIZE, opponent.rect.y))
            self.teleport_target = (target_x, target_y)
            self.cooldown = 40
            self.ki = max(0, self.ki - 5)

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

    def kamehameha_20x(self, opponent, explosions):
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
        elif self.char['name'] == 'Super 17':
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
        elif self.char['name'] == 'Super 17':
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
                    if event.key == pygame.K_e and player.char['name'] == 'Piccolo': player.transform()
                    if event.key == pygame.K_a: player.fuse('vegito')
                    if event.key == pygame.K_r: player.fuse('gogeta')
                    if event.key == pygame.K_s and keys[pygame.K_x]: player.super_kamehameha()
                    if event.key == pygame.K_x:
                        if player.char['name'] == 'Goku' and TRANSFORMATIONS[player.trans_level]['name'] == 'SSJ4':
                            player.kamehameha_20x(ai, explosions)
                    if event.key == pygame.K_t: player.t_attack(ai, explosions)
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
                if keys[pygame.K_e] and player.char['name'] != 'Piccolo': player.special2(ai, explosions)
        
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
