"""Dragon Fighters application composition root.

This file initializes Pygame and coordinates independent game modules. Keep gameplay
implementations in their focused modules described in ARCHITECTURE.md.
"""
import random
import sys

import pygame

from character_selection import char_select_menu
from effects import Explosion
from fighter import Fighter
from game_config import CHARACTERS, FLY_SPEED, HEIGHT, PLAYER_SIZE, PLAYER_SPEED, TRANSFORMATIONS, WIDTH
from game_ui import draw_battle_hud
from stage_selection import BattleMap, map_select_menu

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Dragon Fighters')
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)


def main():
    player_idx = char_select_menu(screen, clock, font, CHARACTERS, 'CHOOSE YOUR CHARACTER')
    ai_idx = char_select_menu(screen, clock, font, CHARACTERS, 'CHOOSE YOUR OPPONENT')
    active_map = BattleMap(map_select_menu(screen, clock, font))
    player = Fighter(100, HEIGHT - PLAYER_SIZE, CHARACTERS[player_idx], 1, screen, font, active_map)
    ai = Fighter(WIDTH - 180, HEIGHT - PLAYER_SIZE, CHARACTERS[ai_idx], -1, screen, font, active_map)
    ai_timer = 0
    winner = None
    explosions = []
    clashing = False
    clash_count_player = 0
    clash_count_ai = 0
    while True:
        keys = pygame.key.get_pressed()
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
                    if event.key == pygame.K_q and player.char['name'] == 'Gogeta': player.special1(ai, explosions)
                    if event.key == pygame.K_e and player.char['name'] == 'Gogeta': player.special2(ai, explosions)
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
                if keys[pygame.K_UP] and not player.is_flying: player.is_flying = True; player.fly(-FLY_SPEED)
                if keys[pygame.K_DOWN] and player.is_flying: player.fly(FLY_SPEED)
                if keys[pygame.K_k]: player.kick(ai)
                if keys[pygame.K_f]: player.punch(ai)
                if keys[pygame.K_d]:
                    if player.char['name'] == 'Jiren': player.wind_hit(ai)
                    else: player.kamehameha()
                if keys[pygame.K_q] and player.char['name'] != 'Gogeta': player.special1(ai, explosions)
                if keys[pygame.K_e] and player.char['name'] not in ['Piccolo', 'Gogeta']: player.special2(ai, explosions)
        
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
        player.gogeta_attack_hit(ai, explosions)
        ai.gogeta_attack_hit(player, explosions)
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
        active_map.draw(screen)
        player.draw(); ai.draw()
        for e in explosions: e.draw(screen)
        draw_battle_hud(
            screen, font, player, ai, clashing, clash_count_player, clash_count_ai
        )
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
