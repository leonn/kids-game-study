"""Reusable direct combat actions, including punches, kicks, beams, and teleporting."""

import pygame

from game_config import HEIGHT, MAX_HEALTH, PLAYER_SIZE, TRANSFORMATIONS, WIDTH
from player_animation import ANIM_STATES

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

def wind_hit(self, opponent):
    screen = self.screen
    """Jiren's quick D attack: a short-range blast of air pressure."""
    if self.is_defending or self.cooldown > 0 or self.ki < 5: return
    self.cooldown = 25
    self.ki -= 5
    self.set_state('attack', 12)
    hit_x = self.rect.centerx + self.facing * 70
    hit_rect = pygame.Rect(hit_x - 55, self.rect.centery - 45, 110, 90)
    pygame.draw.arc(screen, (235, 235, 255), hit_rect, 0, 3.14, 8)
    pygame.draw.arc(screen, (150, 210, 255), hit_rect.inflate(-20, -20), 0, 3.14, 5)
    if hit_rect.colliderect(opponent.rect):
        opponent.take_damage(24 * self.get_damage_mult(), 18)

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
