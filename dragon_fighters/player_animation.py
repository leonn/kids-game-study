"""Sprite loading, state transitions, and fighter rendering."""

ANIM_STATES = {
    "idle": 2, "attack": 1, "damage": 1, "fusion": 2, "defense": 1,
    "charge": 2, "kamehameha": 12, "teleport": 3,
}

import os
import random
import pygame

from game_config import ASSET_DIR, TRANSFORMATIONS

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
            if self.char['name'] == 'Vegeta':
                allowed = allowed or t_name in [
                    'super_saiyan_blue_evolution', 'ultra_ego'
                ]
        elif self.char['name'] == 'Jiren':
            allowed = t_name in ['half_power', 'full_power']
        
        if not allowed: continue
        
        for state, frames in ANIM_STATES.items():
            for f in range(frames):
                path = ASSET_DIR / f"{name}_{t_name}_{state}_{f}.png"
                if os.path.exists(path):
                    img = pygame.image.load(path).convert_alpha()
                    self.sprite_cache[(t_name, state, f)] = img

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

def draw(self):
    screen = self.screen
    font = self.font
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
        if self.char['name'] == 'Jiren':
            h_color = (255, 140, 0)  # Jiren's ki is orange in every form.
        if not h_color: h_color = (255, 255, 255)
        is_jiren_full_power = (
            self.char['name'] == 'Jiren' and
            TRANSFORMATIONS[self.trans_level]['name'] == 'Full Power'
        )
        aura_count = 7 if is_jiren_full_power else 5 if self.is_charging else 3
        for i in range(aura_count):
            offset = (pygame.time.get_ticks() // 100 + i * 5) % 15
            if self.is_charging: offset += random.randint(0, 10)
            aura_size = 42 if is_jiren_full_power else 10
            aura_rect = self.rect.inflate(aura_size + offset, aura_size + offset)
            aura_surf = pygame.Surface((aura_rect.width, aura_rect.height), pygame.SRCALPHA)
            alpha = 150 - offset * 8
            if is_jiren_full_power: alpha = min(255, alpha + 35)
            if self.is_charging: alpha = min(255, alpha + 50)
            pygame.draw.ellipse(aura_surf, (*h_color, alpha), (0,0, aura_rect.width, aura_rect.height), 2)
            screen.blit(aura_surf, (aura_rect.x, aura_rect.y))

    display_name = self.char['name']
    if self.trans_level > 0:
        t_name = TRANSFORMATIONS[self.trans_level]['name']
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
        elif self.char['name'] == 'Jiren':
            color = (255, 140, 0)
            core_color = (255, 220, 120)
        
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

    if self.stardust:
        pos = (int(self.stardust['x']), int(self.stardust['y']))
        pygame.draw.circle(screen, (165, 105, 235), pos, 30)
        pygame.draw.circle(screen, (210, 170, 255), pos, 24)
        pygame.draw.circle(screen, (245, 230, 255), pos, 12)

    if self.gogeta_barrage_timer > 0 and self.gogeta_barrage_target:
        origin = (self.rect.centerx, self.rect.bottom - 24)
        target = self.gogeta_barrage_target.rect
        for _ in range(10):
            end = (random.randint(target.left, target.right), random.randint(target.top, target.bottom))
            start = (origin[0] + random.randint(-22, 22), origin[1] + random.randint(-10, 10))
            pygame.draw.line(screen, (0, 70, 220), start, end, 8)
            pygame.draw.line(screen, (80, 190, 255), start, end, 4)
            pygame.draw.line(screen, (220, 245, 255), start, end, 1)
