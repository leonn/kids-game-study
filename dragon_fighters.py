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
    {'name': 'Freeza', 'color': (200, 200, 255)},
    {'name': 'Dabura', 'color': (200, 0, 100)},
    {'name': 'Vegito', 'color': (0, 0, 255)}
]

TRANSFORMATIONS = [
    {'name': 'Base', 'hair': None, 'mult': 1.0},
    {'name': 'SSJ', 'hair': (255, 255, 0), 'mult': 1.8},
    {'name': 'SSJ2', 'hair': (255, 255, 150), 'mult': 2.5},
    {'name': 'SSJ3', 'hair': (255, 255, 0), 'mult': 3.5},
    {'name': 'SSJ4', 'hair': (50, 0, 0), 'mult': 5.0}, # Dark red/black hair
    {'name': 'God', 'hair': (255, 50, 50), 'mult': 7.0},
    {'name': 'Blue', 'hair': (50, 150, 255), 'mult': 10.0},
    {'name': 'Rose', 'hair': (255, 100, 255), 'mult': 12.0},
    {'name': 'SSJ3 Rose', 'hair': (255, 100, 255), 'mult': 15.0},
    {'name': 'Golden', 'hair': None, 'mult': 11.0},
    {'name': 'Black', 'hair': None, 'mult': 20.0},
]

PLAYER_SIZE = 80
PLAYER_SPEED = 8
FLY_SPEED = 6
JUMP_POWER = 18
GRAVITY = 1.2
MAX_HEALTH = 1000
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
            if self.char['name'] == 'Goku Black':
                if t_name not in ['base', 'rose', 'ssj3_rose']: continue
            elif self.char['name'] == 'Freeza':
                if t_name not in ['base', 'golden', 'black']: continue
            elif self.char['name'] not in ['Goku', 'Vegeta', 'Vegito'] and t_name != 'base':
                continue
            if self.char['name'] in ['Goku', 'Vegeta', 'Vegito'] and t_name in ['rose', 'ssj3_rose']:
                continue
            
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
        if self.char['name'] == 'Goku Black':
            if self.trans_level == 0:
                self.trans_level = 7 # Rose
                self.health = min(MAX_HEALTH, self.health + 100)
                self.set_state('fusion', 30)
            elif self.trans_level == 7:
                self.trans_level = 8 # SSJ3 Rose
                self.health = min(MAX_HEALTH, self.health + 200)
                self.set_state('fusion', 40)
        elif self.char['name'] == 'Freeza':
            if self.trans_level == 0:
                self.trans_level = 9 # Golden (Check TRANSFORMATIONS index)
                self.health = min(MAX_HEALTH, self.health + 150)
                self.set_state('fusion', 30)
            elif self.trans_level == 9:
                self.trans_level = 10 # Black
                self.health = min(MAX_HEALTH, self.health + 400)
                self.set_state('fusion', 50)
        elif self.char['name'] in ['Goku', 'Vegeta', 'Vegito']:
            if self.trans_level < 6: # Stop at Blue (index 6)
                self.trans_level += 1
                self.health = min(MAX_HEALTH, self.health + 10)

    def fuse(self):
        if self.char['name'] in ['Goku', 'Vegeta'] and not self.is_vegito:
            self.char = CHARACTERS[7] # Vegito
            self.is_vegito = True
            self.color = self.char['color']
            self.health = MAX_HEALTH
            self.sprite_cache = {}
            self.load_sprites()
            self.set_state('fusion', 60)

    def set_state(self, state, duration=0):
        # Damage and Fusion have highest priority
        if self.state in ['damage', 'fusion'] and self.state_timer > 0:
            if state not in ['damage', 'fusion']:
                return
        
        # Defense state is maintained by update() if is_defending is True
        # but can be interrupted by Damage or Fusion
        if self.state == 'defense' and state not in ['damage', 'fusion', 'idle']:
            return

        self.state = state
        self.state_timer = duration
        self.frame = 0
        self.frame_timer = 0

    def take_damage(self, amount, state_duration):
        if self.is_defending:
            amount *= 0.3
            # Keep defense state if already in it
            if self.state != 'defense':
                self.set_state('defense', 5)
        else:
            self.set_state('damage', state_duration)
        self.health -= amount

    def toggle_fly(self):
        self.is_flying = not self.is_flying
        if not self.is_flying:
            self.vel_y = 0

    def charge(self):
        if self.on_ground:
            self.is_charging = True
            self.set_state('charge', 2)
            self.ki = min(self.max_ki, self.ki + 0.8)

    def draw(self):
        t_name = TRANSFORMATIONS[self.trans_level]['name'].lower()
        sprite = self.sprite_cache.get((t_name, self.state, self.frame))
        # Fallbacks
        if not sprite: sprite = self.sprite_cache.get((t_name, 'idle', 0))
        if not sprite: sprite = self.sprite_cache.get(('base', 'idle', 0))
        
        if sprite:
            if self.facing == -1:
                sprite = pygame.transform.flip(sprite, True, False)
            screen.blit(sprite, self.rect)
        else:
            pygame.draw.rect(screen, self.color, self.rect)
        
        # Aura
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

        # Name
        display_name = self.char['name']
        if self.trans_level > 0:
            display_name += f" {TRANSFORMATIONS[self.trans_level]['name']}"
        name_text = font.render(display_name, True, (255,255,255))
        screen.blit(name_text, (self.rect.x, self.rect.y - 28))
        
        # Kamehameha Stream
        beam_rect = self.get_beam_rect()
        if beam_rect:
            color = (0, 200, 255)
            core_color = (255, 255, 255)
            if self.char['name'] == 'Goku Black': 
                color = (150, 0, 150)
                core_color = (255, 200, 255)
            
            pulse = (pygame.time.get_ticks() // 20) % 15
            if self.facing == 1:
                head_pos = (beam_rect.right, beam_rect.centery)
            else:
                head_pos = (beam_rect.left, beam_rect.centery)
            
            # Draw outer beam
            pygame.draw.rect(screen, color, beam_rect.inflate(0, pulse))
            # Draw inner core
            pygame.draw.rect(screen, core_color, beam_rect.inflate(0, -15))
            
            # Powerball head
            pygame.draw.circle(screen, color, head_pos, 30 + pulse)
            pygame.draw.circle(screen, core_color, head_pos, 15 + pulse // 2)
            
            # Optional extra glow
            pygame.draw.rect(screen, (255, 255, 255), beam_rect.inflate(0, pulse//2), 1)

    def move(self, dx):
        if self.is_defending: return # Can't move while defending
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
            
        # Defense logic - persistent state
        if self.is_defending:
            if self.state != 'defense':
                self.set_state('defense', 2)
            else:
                self.state_timer = 2 # Keep it alive as long as Z is held
        
        # Animation updates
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

        # Beam updates
        if self.beam_timer > 0:
            self.beam_timer -= 1
            if not self.beam_stopped:
                self.beam_width += KAMEHAMEHA_SPEED
        else:
            self.beam_width = 0
            self.beam_stopped = False

        # Cooldowns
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
            # Consumes some ki but damage scales with current ki
            self.current_ki_mult = 1.0 + (self.ki / 100.0) 
            self.ki = max(0, self.ki - 10)

    def kamehameha_hit(self, opponent, explosions):
        beam_rect = self.get_beam_rect()
        if beam_rect:
            mult = self.get_damage_mult() * getattr(self, 'current_ki_mult', 1.0)
            
            if beam_rect.colliderect(opponent.rect):
                self.beam_stopped = True
                # Damage every 4 frames of the stream
                if self.beam_timer % 4 == 0:
                    dmg = 8 # Lower per-tick damage since it hits more often
                    if self.char['name'] == 'Goku': dmg = 10
                    elif self.char['name'] == 'Vegeta': dmg = 12
                    elif self.char['name'] == 'Goku Black': dmg = 11
                    elif self.char['name'] == 'Vegito': dmg = 15
                    opponent.take_damage(dmg * mult, 8)
                    # Spawn impact explosion
                    explosions.append(Explosion(opponent.rect.centerx, opponent.rect.centery, self.color))

    def special1(self, opponent):
        if self.is_defending: return
        if self.ki < 30: return
        
        ki_boost = self.ki / 30.0 # Multiplier based on current Ki
        self.ki = 0 # Consumes all Ki
        
        self.set_state('attack', 30)
        mult = self.get_damage_mult() * ki_boost
        color = self.color
        if self.char['name'] == 'Goku Black': color = (200, 0, 200)
        elif self.char['name'] == 'Vegito': color = (0, 255, 255)
        
        effect_rect = pygame.Rect(opponent.rect.centerx-60, opponent.rect.centery-60, 120, 120)
        pygame.draw.ellipse(screen, color, effect_rect, 0)
        pygame.display.flip()
        pygame.time.wait(200)
        
        dmg = 25
        if self.char['name'] == 'Goku': dmg = 40
        elif self.char['name'] == 'Vegeta': dmg = 35
        elif self.char['name'] == 'Goku Black': dmg = 45
        elif self.char['name'] == 'Vegito': dmg = 60
        opponent.take_damage(dmg * mult, 30)

    def special2(self, opponent):
        if self.is_defending: return
        if self.ki < 30: return
        
        ki_boost = self.ki / 30.0
        self.ki = 0
        
        self.set_state('attack', 20)
        mult = self.get_damage_mult() * ki_boost
        self.health = min(MAX_HEALTH, self.health + 10 * mult)
        opponent.take_damage(10 * mult, 10)

def draw_health_bar(x, y, health, color):
    pygame.draw.rect(screen, (200,0,0), (x, y, 200, 20))
    pygame.draw.rect(screen, color, (x, y, max(0, int(200*health/MAX_HEALTH)), 20))
    pygame.draw.rect(screen, (255,255,255), (x, y, 200, 20), 2)

def draw_ki_bar(x, y, ki):
    pygame.draw.rect(screen, (50,50,50), (x, y, 150, 12))
    pygame.draw.rect(screen, (0, 200, 255), (x, y, max(0, int(150*ki/100)), 12))
    pygame.draw.rect(screen, (255,255,255), (x, y, 150, 12), 1)

def char_select_menu():
    selected = 0
    selectable_chars = CHARACTERS[:7]
    
    # Pre-load animated idle frames for the menu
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
    start_x = (WIDTH - (cols * cell_size)) // 2
    start_y = 350
    
    while True:
        screen.fill((30, 30, 30))
        
        # Animation logic: toggle frame every 300ms
        current_frame = (pygame.time.get_ticks() // 300) % ANIM_STATES['idle']
        
        # Title
        title = font.render('CHOOSE YOUR FIGHTER', True, (255, 255, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))
        
        # Draw selection grid
        for i, char in enumerate(selectable_chars):
            x = start_x + i * cell_size
            y = start_y
            
            # Draw highlight if selected
            if i == selected:
                pygame.draw.rect(screen, (255, 255, 255), (x-5, y-5, 90, 90), 4)
                
            # Draw animated sprite
            char_frames = menu_animations[i]
            screen.blit(char_frames[current_frame], (x, y))
            
        # Draw preview of selected character
        selected_char = selectable_chars[selected]
        selected_frames = menu_animations[selected]
        selected_img = selected_frames[current_frame]
        
        # Scale up image for preview (2x)
        preview_img = pygame.transform.scale(selected_img, (160, 160))
        preview_x = WIDTH // 2 - 80
        preview_y = 150
        screen.blit(preview_img, (preview_x, preview_y))
        
        # Draw selected character name
        name_text = font.render(selected_char['name'].upper(), True, (255, 255, 255))
        screen.blit(name_text, (WIDTH // 2 - name_text.get_width() // 2, 110))
        
        # Instructions
        msg = font.render('Use ← → and ENTER', True, (150, 150, 150))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT - 40))
        
        pygame.display.flip()
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected = (selected - 1) % len(selectable_chars)
                elif event.key == pygame.K_RIGHT:
                    selected = (selected + 1) % len(selectable_chars)
                elif event.key == pygame.K_RETURN:
                    return selected

def main():
    player_idx = char_select_menu()
    ai_idx = random.choice([i for i in range(len(CHARACTERS)-1) if i != player_idx])
    player = Fighter(100, HEIGHT-PLAYER_SIZE, CHARACTERS[player_idx], 1)
    ai = Fighter(WIDTH-180, HEIGHT-PLAYER_SIZE, CHARACTERS[ai_idx], -1)
    ai_timer = 0
    winner = None
    explosions = []
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w: player.transform()
                if event.key == pygame.K_a: player.fuse()
                if event.key == pygame.K_SPACE: player.jump()
                if event.key == pygame.K_UP:
                    player.up_press_count += 1
                    if player.up_press_count == 2 and player.up_press_timer > 0:
                        player.toggle_fly(); player.up_press_count = 0
                    player.up_press_timer = 20

        keys = pygame.key.get_pressed()
        player.is_defending = keys[pygame.K_z]
        player.is_charging = keys[pygame.K_c]

        if player.is_charging:
            player.charge()
        elif not player.is_defending:
            if keys[pygame.K_LEFT]: player.facing = -1; player.move(PLAYER_SPEED)
            if keys[pygame.K_RIGHT]: player.facing = 1; player.move(PLAYER_SPEED)
            if keys[pygame.K_UP] and player.is_flying: player.fly(-FLY_SPEED)
            if keys[pygame.K_DOWN] and player.is_flying: player.fly(FLY_SPEED)
            if keys[pygame.K_k]: player.kick(ai)
            if keys[pygame.K_f]: player.punch(ai)
            if keys[pygame.K_d]: player.kamehameha()
            if keys[pygame.K_q]: player.special1(ai)
            if keys[pygame.K_e]: player.special2(ai)

        if ai_timer == 0:
            ai_action = random.choice(['move_left', 'move_right', 'jump', 'punch', 'kick', 'kamehameha', 'special1', 'special2', 'transform', 'idle', 'toggle_fly', 'defend', 'charge'])
            if ai_action == 'move_left': ai.facing = -1; ai.move(PLAYER_SPEED); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'move_right': ai.facing = 1; ai.move(PLAYER_SPEED); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'jump': ai.jump(); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'punch': ai.punch(player); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'kick': ai.kick(player); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'kamehameha': ai.kamehameha(); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'special1': ai.special1(player); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'special2': ai.special2(player); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'transform': ai.transform(); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'toggle_fly': ai.toggle_fly(); ai.is_defending = False; ai.is_charging = False
            elif ai_action == 'defend': ai.is_defending = True; ai.is_charging = False
            elif ai_action == 'charge': ai.is_defending = False; ai.is_charging = True
            ai_timer = random.randint(10, 25)
        else: ai_timer -= 1
        
        if ai.is_charging:
            ai.charge()
        
        if ai.is_flying:
            if ai.rect.centery > player.rect.centery + 20: ai.fly(-FLY_SPEED)
            elif ai.rect.centery < player.rect.centery - 20: ai.fly(FLY_SPEED)

        player.update()
        ai.update()
        player.kamehameha_hit(ai, explosions)
        ai.kamehameha_hit(player, explosions)

        # Beam vs Beam clashing
        p_beam = player.get_beam_rect()
        ai_beam = ai.get_beam_rect()
        if p_beam and ai_beam and p_beam.colliderect(ai_beam):
            player.beam_stopped = True
            ai.beam_stopped = True
            # Calculate collision point between the two powerballs
            contact_x = (p_beam.right if player.facing == 1 else p_beam.left + 
                         ai_beam.left if ai.facing == 1 else ai_beam.right) // 2
            explosions.append(Explosion(contact_x, p_beam.centery, (255, 255, 255)))

        for e in explosions[:]:
            e.update()
            if e.timer <= 0: explosions.remove(e)
        
        screen.fill((150, 150, 150))
        player.draw()
        ai.draw()
        for e in explosions: e.draw(screen)
        draw_health_bar(50, 30, player.health, player.color)
        draw_health_bar(WIDTH-250, 30, ai.health, ai.color)
        draw_ki_bar(50, 55, player.ki)
        draw_ki_bar(WIDTH-200, 55, ai.ki)
        screen.blit(font.render('VOCÊ', True, (255,255,255)), (50, 5))
        screen.blit(font.render('IA', True, (255,255,255)), (WIDTH-250, 5))
        
        instr = font.render('W: Transf | A: Fuse | SPACE: Jump | UPx2: Fly | Z: Block | C: Charge', True, (50,50,50))
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 10))
        instr2 = font.render('F: Punch | K: Kick | D: Kamehameha | Q/E: Special (30% Ki)', True, (50,50,50))
        screen.blit(instr2, (WIDTH//2 - instr2.get_width()//2, 40))

        if player.health <= 0: winner = 'IA'
        if ai.health <= 0: winner = 'VOCÊ'
        if winner:
            over_text = font.render(f'{winner} venceu!', True, (255,255,0))
            screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 30))
            pygame.display.flip()
            pygame.time.wait(2500)
            return main()
        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    main()
