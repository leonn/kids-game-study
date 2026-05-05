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
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Dragon Fighters')
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# --- Characters ---
CHARACTERS = [
    {'name': 'Goku', 'color': (255, 200, 0)},
    {'name': 'Vegeta', 'color': (0, 0, 200)},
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
]

PLAYER_SIZE = 80
PLAYER_SPEED = 8
JUMP_POWER = 18
GRAVITY = 1.2
MAX_HEALTH = 120
KAMEHAMEHA_SPEED = 18
KAMEHAMEHA_SIZE = (60, 30)

# --- Character Class ---
class Fighter:
    def __init__(self, x, y, char, facing):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.char = char
        self.color = char['color']
        self.facing = facing  # 1 for right, -1 for left
        self.vel_y = 0
        self.on_ground = True
        self.health = MAX_HEALTH
        self.kamehamehas = []
        self.cooldown = 0
        self.kick_cooldown = 0
        self.punch_cooldown = 0
        self.trans_level = 0
        self.is_vegito = False
        self.sprite_cache = {}
        self.load_sprites()

    def load_sprites(self):
        name = self.char['name'].lower().replace(' ', '_')
        for t in TRANSFORMATIONS:
            t_name = t['name'].lower()
            # Only Goku, Vegeta, Vegito have multiple forms in our asset gen
            if self.char['name'] not in ['Goku', 'Vegeta', 'Vegito'] and t_name != 'base':
                continue
            
            path = f"assets/{name}_{t_name}.png"
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self.sprite_cache[t_name] = img

    def get_damage_mult(self):
        mult = TRANSFORMATIONS[self.trans_level]['mult']
        if self.is_vegito:
            mult *= 2.5 # Vegito is much stronger
        return mult

    def transform(self):
        if self.char['name'] in ['Goku', 'Vegeta', 'Vegito']:
            if self.trans_level < len(TRANSFORMATIONS) - 1:
                self.trans_level += 1
                # Heal a bit on transformation
                self.health = min(MAX_HEALTH, self.health + 10)

    def fuse(self):
        if self.char['name'] == 'Goku' and not self.is_vegito:
            self.char = CHARACTERS[6] # Vegito
            self.is_vegito = True
            self.color = self.char['color']
            self.health = MAX_HEALTH # Fusion restores health
            self.sprite_cache = {} # Clear and reload for Vegito
            self.load_sprites()

    def draw(self):
        # Get sprite from cache
        t_name = TRANSFORMATIONS[self.trans_level]['name'].lower()
        # Fallback to base if transformation sprite doesn't exist (for non-saiyans)
        sprite = self.sprite_cache.get(t_name, self.sprite_cache.get('base'))
        
        if sprite:
            if self.facing == -1:
                sprite = pygame.transform.flip(sprite, True, False)
            screen.blit(sprite, self.rect)
        else:
            # Emergency fallback to a rect if no sprite found
            pygame.draw.rect(screen, self.color, self.rect)
        
        # Draw dynamic aura if transformed
        if self.trans_level > 0:
            h_color = TRANSFORMATIONS[self.trans_level]['hair']
            if not h_color: h_color = (255, 255, 255)
            for i in range(3):
                offset = (pygame.time.get_ticks() // 100 + i * 5) % 15
                aura_rect = self.rect.inflate(10 + offset, 10 + offset)
                aura_surf = pygame.Surface((aura_rect.width, aura_rect.height), pygame.SRCALPHA)
                alpha = 150 - offset * 8
                pygame.draw.ellipse(aura_surf, (*h_color, alpha), (0,0, aura_rect.width, aura_rect.height), 2)
                screen.blit(aura_surf, (aura_rect.x, aura_rect.y))

        # Draw name and transformation
        display_name = self.char['name']
        if self.trans_level > 0:
            display_name += f" {TRANSFORMATIONS[self.trans_level]['name']}"
        name_text = font.render(display_name, True, (255,255,255))
        screen.blit(name_text, (self.rect.x, self.rect.y - 28))
        
        # Draw kamehamehas
        for k in self.kamehamehas:
            pygame.draw.ellipse(screen, (0, 200, 255), k)
    def move(self, dx):
        self.rect.x += dx * self.facing
        self.rect.x = max(0, min(WIDTH - PLAYER_SIZE, self.rect.x))
    def jump(self):
        if self.on_ground:
            self.vel_y = -JUMP_POWER
            self.on_ground = False
    def update(self):
        self.rect.y += self.vel_y
        self.vel_y += GRAVITY
        if self.rect.y >= HEIGHT - PLAYER_SIZE:
            self.rect.y = HEIGHT - PLAYER_SIZE
            self.vel_y = 0
            self.on_ground = True
        # Update kamehamehas
        for k in self.kamehamehas:
            k.x += KAMEHAMEHA_SPEED * self.facing
        self.kamehamehas = [k for k in self.kamehamehas if 0 <= k.x <= WIDTH]
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.kick_cooldown > 0:
            self.kick_cooldown -= 1
        if self.punch_cooldown > 0:
            self.punch_cooldown -= 1
    def special1(self, opponent):
        # Q: Ultimate attack (visible effect)
        mult = self.get_damage_mult()
        if self.char['name'] == 'Goku':
            color = (255, 255, 0)
        elif self.char['name'] == 'Vegeta':
            color = (0, 0, 255)
        elif self.char['name'] == 'Vegito':
            color = (0, 255, 255)
        elif self.char['name'] == 'Majin Buu':
            color = (255, 100, 200)
        elif self.char['name'] == 'Piccolo':
            color = (0, 255, 0)
        elif self.char['name'] == 'Freeza':
            color = (200, 200, 255)
        elif self.char['name'] == 'Dabura':
            color = (255, 0, 0)
        else:
            color = (255, 255, 255)
        # Draw a big flash
        effect_rect = pygame.Rect(opponent.rect.centerx-60, opponent.rect.centery-60, 120, 120)
        pygame.draw.ellipse(screen, color, effect_rect, 0)
        pygame.display.flip()
        pygame.time.wait(300)
        # Damage and effects
        if self.char['name'] == 'Goku':
            opponent.health -= 40 * mult # Spirit Bomb
        elif self.char['name'] == 'Vegeta':
            opponent.health -= 35 * mult # Final Flash
        elif self.char['name'] == 'Vegito':
            opponent.health -= 60 * mult # Final Kamehameha
        elif self.char['name'] == 'Majin Buu':
            opponent.health -= 20 * mult
            self.health = min(MAX_HEALTH, self.health + 20)  # Heal
        elif self.char['name'] == 'Piccolo':
            opponent.health -= 30 * mult
            self.health = min(MAX_HEALTH, self.health + 10)
        elif self.char['name'] == 'Freeza':
            opponent.health -= 32 * mult
            opponent.cooldown += 30
        elif self.char['name'] == 'Dabura':
            opponent.health -= 28 * mult
            opponent.punch_cooldown += 30
        else:
            opponent.health -= 25 * mult

    def special2(self, opponent):
        # E: Defensive or area attack (visible effect)
        mult = self.get_damage_mult()
        if self.char['name'] == 'Goku':
            color = (0, 255, 255)
        elif self.char['name'] == 'Vegeta':
            color = (255, 255, 0)
        elif self.char['name'] == 'Vegito':
            color = (255, 255, 255)
        elif self.char['name'] == 'Majin Buu':
            color = (255, 200, 255)
        elif self.char['name'] == 'Piccolo':
            color = (0, 255, 100)
        elif self.char['name'] == 'Freeza':
            color = (100, 100, 255)
        elif self.char['name'] == 'Dabura':
            color = (255, 0, 100)
        else:
            color = (255, 255, 255)
        # Draw a medium flash
        effect_rect = pygame.Rect(self.rect.centerx-40, self.rect.centery-40, 80, 80)
        pygame.draw.ellipse(screen, color, effect_rect, 0)
        pygame.display.flip()
        pygame.time.wait(200)
        # Effects
        if self.char['name'] == 'Goku':
            self.health = min(MAX_HEALTH, self.health + 15 * mult)  # Heal
        elif self.char['name'] == 'Vegeta':
            opponent.health -= 18 * mult
            self.health = min(MAX_HEALTH, self.health + 8)
        elif self.char['name'] == 'Vegito':
            opponent.health -= 25 * mult
            self.health = min(MAX_HEALTH, self.health + 15)
        elif self.char['name'] == 'Majin Buu':
            opponent.health -= 10 * mult
            opponent.kick_cooldown += 20
        elif self.char['name'] == 'Piccolo':
            opponent.health -= 12 * mult
            opponent.vel_y = -JUMP_POWER
        elif self.char['name'] == 'Freeza':
            opponent.health -= 15 * mult
            self.cooldown = 0
        elif self.char['name'] == 'Dabura':
            opponent.health -= 10 * mult
            self.kick_cooldown = 0
        else:
            opponent.health -= 10 * mult

    def punch(self, opponent):
        # F: Unique punch for each character
        mult = self.get_damage_mult()
        if self.punch_cooldown == 0 and self.rect.colliderect(opponent.rect):
            if self.char['name'] == 'Goku':
                opponent.health -= 10 * mult # Fast punch
            elif self.char['name'] == 'Vegeta':
                opponent.health -= 12 * mult # Strong punch
            elif self.char['name'] == 'Vegito':
                opponent.health -= 18 * mult
            elif self.char['name'] == 'Majin Buu':
                opponent.health -= 8 * mult  # Punch + heal
                self.health = min(MAX_HEALTH, self.health + 4)
            elif self.char['name'] == 'Piccolo':
                opponent.health -= 9 * mult  # Punch + small range
                self.rect.x += 5 * self.facing
            elif self.char['name'] == 'Freeza':
                opponent.health -= 7 * mult  # Punch + chance to stun
                if random.random() < 0.2:
                    opponent.vel_y = -JUMP_POWER // 2
            elif self.char['name'] == 'Dabura':
                opponent.health -= 8 * mult  # Punch + poison
                opponent.kick_cooldown += 10
            else:
                opponent.health -= 8 * mult
            self.punch_cooldown = 20
    def kick(self, opponent):
        # K: Unique kick for each character
        mult = self.get_damage_mult()
        if self.kick_cooldown == 0 and self.rect.colliderect(opponent.rect):
            if self.char['name'] == 'Goku':
                opponent.health -= 14 * mult # Strong kick
            elif self.char['name'] == 'Vegeta':
                opponent.health -= 10 * mult # Fast double kick
                self.kick_cooldown = 10
            elif self.char['name'] == 'Vegito':
                opponent.health -= 22 * mult
            elif self.char['name'] == 'Majin Buu':
                opponent.health -= 10 * mult # Kick + bounce
                self.vel_y = -JUMP_POWER // 2
            elif self.char['name'] == 'Piccolo':
                opponent.health -= 11 * mult # Kick + push
                opponent.rect.x += 10 * self.facing
            elif self.char['name'] == 'Freeza':
                opponent.health -= 9 * mult  # Kick + slow
                opponent.cooldown += 10
            elif self.char['name'] == 'Dabura':
                opponent.health -= 13 * mult # Heavy kick
            else:
                opponent.health -= 12 * mult
            self.kick_cooldown = 30
    def kamehameha(self):
        # D: Unique special for each character
        if self.cooldown == 0:
            kx = self.rect.centerx + self.facing * PLAYER_SIZE//2
            ky = self.rect.centery
            k = pygame.Rect(kx, ky, *KAMEHAMEHA_SIZE)
            self.kamehamehas.append(k)
            if self.char['name'] == 'Goku':
                self.cooldown = 40  # Fast kamehameha
            elif self.char['name'] == 'Vegeta':
                self.cooldown = 60  # Big Bang Attack
            elif self.char['name'] == 'Vegito':
                self.cooldown = 35
            elif self.char['name'] == 'Majin Buu':
                self.cooldown = 50  # Chocolate Beam
            elif self.char['name'] == 'Piccolo':
                self.cooldown = 55  # Special Beam Cannon
            elif self.char['name'] == 'Freeza':
                self.cooldown = 45  # Death Beam
            elif self.char['name'] == 'Dabura':
                self.cooldown = 70  # Evil Flame
            else:
                self.cooldown = 60
    def kamehameha_hit(self, opponent):
        mult = self.get_damage_mult()
        for k in self.kamehamehas:
            if k.colliderect(opponent.rect):
                # Unique kamehameha effect
                if self.char['name'] == 'Goku':
                    opponent.health -= 30 * mult
                elif self.char['name'] == 'Vegeta':
                    opponent.health -= 40 * mult
                elif self.char['name'] == 'Vegito':
                    opponent.health -= 50 * mult
                elif self.char['name'] == 'Majin Buu':
                    opponent.health -= 18 * mult
                    self.health = min(MAX_HEALTH, self.health + 10)
                elif self.char['name'] == 'Piccolo':
                    opponent.health -= 28 * mult
                    opponent.vel_y = -JUMP_POWER
                elif self.char['name'] == 'Freeza':
                    opponent.health -= 22 * mult
                    opponent.cooldown += 20
                elif self.char['name'] == 'Dabura':
                    opponent.health -= 45 * mult
                else:
                    opponent.health -= 25 * mult
                self.kamehamehas.remove(k)

def draw_health_bar(x, y, health, color):
    pygame.draw.rect(screen, (200,0,0), (x, y, 200, 20))
    pygame.draw.rect(screen, color, (x, y, max(0, int(200*health/MAX_HEALTH)), 20))
    pygame.draw.rect(screen, (255,255,255), (x, y, 200, 20), 2)

def char_select_menu():
    selected = 0
    # Only show the first 6 characters (exclude Vegito)
    selectable_chars = CHARACTERS[:6]
    while True:
        screen.fill((30,30,30))
        title = font.render('Escolha seu personagem', True, (255,255,0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 40))
        for i, char in enumerate(selectable_chars):
            color = char['color']
            y = 120 + i*55
            name = char['name']
            rect = pygame.Rect(WIDTH//2-100, y, 200, 40)
            pygame.draw.rect(screen, color, rect, 0 if i==selected else 2)
            name_text = font.render(name, True, (0,0,0))
            screen.blit(name_text, (rect.x+10, rect.y+5))
        msg = font.render('Use ↑↓ e ENTER', True, (255,255,255))
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT-60))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected-1)%len(selectable_chars)
                elif event.key == pygame.K_DOWN:
                    selected = (selected+1)%len(selectable_chars)
                elif event.key == pygame.K_RETURN:
                    return selected

def main():
    player_idx = char_select_menu()
    ai_idx = random.choice([i for i in range(len(CHARACTERS)-1) if i != player_idx])
    player = Fighter(100, HEIGHT-PLAYER_SIZE, CHARACTERS[player_idx], 1)
    ai = Fighter(WIDTH-180, HEIGHT-PLAYER_SIZE, CHARACTERS[ai_idx], -1)
    ai_timer = 0
    winner = None
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    player.transform()
                if event.key == pygame.K_a:
                    player.fuse()
                if event.key == pygame.K_SPACE:
                    player.jump()

        keys = pygame.key.get_pressed()
        # Player movement
        if keys[pygame.K_LEFT]:
            player.facing = -1
            player.move(PLAYER_SPEED)
        if keys[pygame.K_RIGHT]:
            player.facing = 1
            player.move(PLAYER_SPEED)
            
        # Player combat controls
        if keys[pygame.K_k]:
            player.kick(ai)
        if keys[pygame.K_f]:
            player.punch(ai)
        if keys[pygame.K_d]:
            player.kamehameha()
        if keys[pygame.K_q]:
            player.special1(ai)
        if keys[pygame.K_e]:
            player.special2(ai)

        # AI controls (random)
        if ai_timer == 0:
            ai_action = random.choice([
                'move_left', 'move_right', 'jump', 'punch', 'kick', 'kamehameha', 'special1', 'special2', 'transform', 'idle'])
            if ai_action == 'move_left':
                ai.facing = -1
                ai.move(PLAYER_SPEED)
            elif ai_action == 'move_right':
                ai.facing = 1
                ai.move(PLAYER_SPEED)
            elif ai_action == 'jump':
                ai.jump()
            elif ai_action == 'punch':
                ai.punch(player)
            elif ai_action == 'kick':
                ai.kick(player)
            elif ai_action == 'kamehameha':
                ai.kamehameha()
            elif ai_action == 'special1':
                ai.special1(player)
            elif ai_action == 'special2':
                ai.special2(player)
            elif ai_action == 'transform':
                ai.transform()
            ai_timer = random.randint(10, 25)
        else:
            ai_timer -= 1
        
        player.update()
        ai.update()
        player.kamehameha_hit(ai)
        ai.kamehameha_hit(player)
        # Draw everything
        screen.fill((150, 150, 150)) # Grey background for better contrast
        player.draw()
        ai.draw()
        draw_health_bar(50, 30, player.health, player.color)
        draw_health_bar(WIDTH-250, 30, ai.health, ai.color)
        p_label = font.render('VOCÊ', True, (255,255,255))
        ai_label = font.render('IA', True, (255,255,255))
        screen.blit(p_label, (50, 5))
        screen.blit(ai_label, (WIDTH-250, 5))
        
        # Display instructions
        instr = font.render('W: Transform | A: Fuse (Goku) | SPACE: Jump | Arrows: Move', True, (50,50,50))
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 10))
        instr2 = font.render('F: Punch | K: Kick | D: Kamehameha | Q/E: Special', True, (50,50,50))
        screen.blit(instr2, (WIDTH//2 - instr2.get_width()//2, 40))

        if player.health <= 0:
            winner = 'IA'
        if ai.health <= 0:
            winner = 'VOCÊ'
        if winner:
            over_text = font.render(f'{winner} venceu!', True, (255,255,0))
            screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 30))
            pygame.display.flip()
            pygame.time.wait(2500)
            # Restart the game after either player or AI wins
            return main()
        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    main()
