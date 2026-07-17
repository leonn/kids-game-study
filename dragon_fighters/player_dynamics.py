"""Core fighter state, movement, transformation, and per-frame updates."""

import pygame

from game_config import (CHARACTERS, GRAVITY, HEIGHT, JUMP_POWER, KAMEHAMEHA_SPEED, MAX_HEALTH, PLAYER_SIZE, TRANSFORMATIONS, WIDTH)
from player_animation import ANIM_STATES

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

def get_damage_mult(self):
    mult = TRANSFORMATIONS[self.trans_level]['mult']
    if self.is_vegito:
        mult *= 1.25
    return mult

def gogeta_special_damage(self):
    """Return Gogeta's Q/E special base damage for the current form."""
    return 110 + self.trans_level * 10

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
    elif self.char['name'] == 'Jiren':
        curr_name = TRANSFORMATIONS[self.trans_level]['name']
        if curr_name == 'Base': self.trans_level = find_trans('Half Power')
        elif curr_name == 'Half Power': self.trans_level = find_trans('Full Power')
        self.health = min(MAX_HEALTH, self.health + 120)
    elif self.char['name'] in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
        max_level = 8 if self.char['name'] == 'Vegeta' else 6
        if self.trans_level < max_level:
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

def take_damage(self, amount, state_duration):
    if self.is_defending:
        amount *= 0.3
        if self.arena:
            self.arena.add_damage(self.rect.center, amount)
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

    if self.stardust:
        self.stardust['x'] += self.stardust['vx']
        self.stardust['y'] += self.stardust['vy']
        if not pygame.Rect(int(self.stardust['x']) - 24, int(self.stardust['y']) - 24, 48, 48).colliderect(
            pygame.Rect(0, 0, WIDTH, HEIGHT)
        ):
            self.stardust = None

    if self.gogeta_barrage_pending and self.teleport_target is None and self.state == 'teleport' and self.frame == ANIM_STATES['teleport'] - 1:
        self.gogeta_barrage_pending = False
        # The activation frame also updates the timer, so 361 yields 360 visible frames.
        self.gogeta_barrage_timer = 361
    if self.gogeta_barrage_timer > 0:
        self.gogeta_barrage_timer -= 1
    elif not self.gogeta_barrage_pending:
        self.gogeta_barrage_target = None
        self.is_flying = self.gogeta_barrage_was_flying

    if self.cooldown > 0: self.cooldown -= 1
    if self.kick_cooldown > 0: self.kick_cooldown -= 1
    if self.punch_cooldown > 0: self.punch_cooldown -= 1
