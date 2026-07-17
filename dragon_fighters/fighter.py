"""Fighter façade that composes focused player-behaviour modules."""
import pygame

import player_actions
import player_animation
import player_dynamics
import player_specials
from game_config import MAX_HEALTH, PLAYER_SIZE


class Fighter:
    """Mutable in-battle fighter state with small delegating behavior methods.

    This class intentionally owns state only. Dynamics, animation, direct actions,
    and cinematic specials are separated into modules so each can evolve independently.
    """

    def __init__(self, x, y, char, facing, screen, font, arena):
        self.screen = screen
        self.font = font
        self.arena = arena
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
        self.stardust = None
        self.gogeta_barrage_timer = 0
        self.gogeta_barrage_target = None
        self.gogeta_barrage_pending = False
        self.gogeta_barrage_was_flying = False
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
        """Delegate to player_dynamics.get_beam_rect; implementation lives with related behavior."""
        return player_dynamics.get_beam_rect(self)

    def is_base_goku_kamehameha(self):
        """Delegate to player_dynamics.is_base_goku_kamehameha; implementation lives with related behavior."""
        return player_dynamics.is_base_goku_kamehameha(self)

    def get_base_goku_kamehameha_hit_rect(self):
        """Delegate to player_dynamics.get_base_goku_kamehameha_hit_rect; implementation lives with related behavior."""
        return player_dynamics.get_base_goku_kamehameha_hit_rect(self)

    def get_damage_mult(self):
        """Delegate to player_dynamics.get_damage_mult; implementation lives with related behavior."""
        return player_dynamics.get_damage_mult(self)

    def gogeta_special_damage(self):
        """Delegate to player_dynamics.gogeta_special_damage; implementation lives with related behavior."""
        return player_dynamics.gogeta_special_damage(self)

    def transform(self):
        """Delegate to player_dynamics.transform; implementation lives with related behavior."""
        return player_dynamics.transform(self)

    def fuse(self, fusion_type='vegito'):
        """Delegate to player_dynamics.fuse; implementation lives with related behavior."""
        return player_dynamics.fuse(self, fusion_type)

    def take_damage(self, amount, state_duration):
        """Delegate to player_dynamics.take_damage; implementation lives with related behavior."""
        return player_dynamics.take_damage(self, amount, state_duration)

    def charge(self):
        """Delegate to player_dynamics.charge; implementation lives with related behavior."""
        return player_dynamics.charge(self)

    def toggle_fly(self):
        """Delegate to player_dynamics.toggle_fly; implementation lives with related behavior."""
        return player_dynamics.toggle_fly(self)

    def move(self, dx):
        """Delegate to player_dynamics.move; implementation lives with related behavior."""
        return player_dynamics.move(self, dx)

    def fly(self, dy):
        """Delegate to player_dynamics.fly; implementation lives with related behavior."""
        return player_dynamics.fly(self, dy)

    def jump(self):
        """Delegate to player_dynamics.jump; implementation lives with related behavior."""
        return player_dynamics.jump(self)

    def update(self):
        """Delegate to player_dynamics.update; implementation lives with related behavior."""
        return player_dynamics.update(self)

    def load_sprites(self):
        """Delegate to player_animation.load_sprites; implementation lives with related behavior."""
        return player_animation.load_sprites(self)

    def set_state(self, state, duration=0):
        """Delegate to player_animation.set_state; implementation lives with related behavior."""
        return player_animation.set_state(self, state, duration)

    def draw(self):
        """Delegate to player_animation.draw; implementation lives with related behavior."""
        return player_animation.draw(self)

    def punch(self, opponent):
        """Delegate to player_actions.punch; implementation lives with related behavior."""
        return player_actions.punch(self, opponent)

    def kick(self, opponent):
        """Delegate to player_actions.kick; implementation lives with related behavior."""
        return player_actions.kick(self, opponent)

    def kamehameha(self):
        """Delegate to player_actions.kamehameha; implementation lives with related behavior."""
        return player_actions.kamehameha(self)

    def wind_hit(self, opponent):
        """Delegate to player_actions.wind_hit; implementation lives with related behavior."""
        return player_actions.wind_hit(self, opponent)

    def t_attack(self, opponent, explosions):
        """Delegate to player_actions.t_attack; implementation lives with related behavior."""
        return player_actions.t_attack(self, opponent, explosions)

    def super_kamehameha(self):
        """Delegate to player_actions.super_kamehameha; implementation lives with related behavior."""
        return player_actions.super_kamehameha(self)

    def gogeta_stardust(self, opponent):
        """Delegate to player_specials.gogeta_stardust; implementation lives with related behavior."""
        return player_specials.gogeta_stardust(self, opponent)

    def gogeta_beam_barrage(self, opponent):
        """Delegate to player_specials.gogeta_beam_barrage; implementation lives with related behavior."""
        return player_specials.gogeta_beam_barrage(self, opponent)

    def gogeta_attack_hit(self, opponent, explosions):
        """Delegate to player_specials.gogeta_attack_hit; implementation lives with related behavior."""
        return player_specials.gogeta_attack_hit(self, opponent, explosions)

    def kamehameha_20x(self, opponent, explosions):
        """Delegate to player_specials.kamehameha_20x; implementation lives with related behavior."""
        return player_specials.kamehameha_20x(self, opponent, explosions)

    def kamehameha_hit(self, opponent, explosions):
        """Delegate to player_specials.kamehameha_hit; implementation lives with related behavior."""
        return player_specials.kamehameha_hit(self, opponent, explosions)

    def special1(self, opponent, explosions):
        """Delegate to player_specials.special1; implementation lives with related behavior."""
        return player_specials.special1(self, opponent, explosions)

    def special2(self, opponent, explosions):
        """Delegate to player_specials.special2; implementation lives with related behavior."""
        return player_specials.special2(self, opponent, explosions)
