"""Heads-up display rendering for a Dragon Fighters battle."""
import pygame

from game_config import HEIGHT, MAX_HEALTH, WIDTH


def draw_health_bar(screen, x, y, health, color):
    """Draw a health meter clamped to the configured maximum health."""
    pygame.draw.rect(screen, (200, 0, 0), (x, y, 200, 20))
    pygame.draw.rect(screen, color, (x, y, max(0, int(200 * health / MAX_HEALTH)), 20))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, 200, 20), 2)


def draw_ki_bar(screen, x, y, ki):
    """Draw a fighter's 0–100 ki meter."""
    pygame.draw.rect(screen, (50, 50, 50), (x, y, 150, 10))
    pygame.draw.rect(screen, (0, 255, 255), (x, y, int(150 * ki / 100), 10))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, 150, 10), 1)


def draw_battle_hud(screen, font, player, ai, clashing, player_count, ai_count):
    """Draw meters, controls, labels, and the optional beam-clash overlay."""
    draw_health_bar(screen, 50, 30, player.health, player.color)
    draw_health_bar(screen, WIDTH - 250, 30, ai.health, ai.color)
    draw_ki_bar(screen, 50, 55, player.ki)
    draw_ki_bar(screen, WIDTH - 200, 55, ai.ki)
    if clashing:
        clash_text = font.render('BEAM CLASH! MASH X!!!', True, (255, 0, 0))
        screen.blit(clash_text, (WIDTH // 2 - clash_text.get_width() // 2, HEIGHT // 2 - 100))
        player_text = font.render(f'VOCÊ: {player_count}/30', True, (255, 255, 255))
        ai_text = font.render(f'IA: {ai_count}/30', True, (255, 255, 255))
        screen.blit(player_text, (WIDTH // 2 - 200, HEIGHT // 2 - 50))
        screen.blit(ai_text, (WIDTH // 2 + 50, HEIGHT // 2 - 50))
        pygame.draw.rect(screen, (50, 50, 50), (WIDTH // 2 - 150, HEIGHT // 2, 300, 20))
        progress = max(0, min(1, (player_count - ai_count + 30) / 60.0))
        pygame.draw.rect(screen, (0, 255, 0), (WIDTH // 2 - 150, HEIGHT // 2, int(300 * progress), 20))
        pygame.draw.rect(screen, (255, 255, 255), (WIDTH // 2 - 150, HEIGHT // 2, 300, 20), 2)
    screen.blit(font.render('VOCÊ', True, (255, 255, 255)), (50, 5))
    screen.blit(font.render('IA', True, (255, 255, 255)), (WIDTH - 250, 5))
    instruction_1 = font.render('W: Transf | A: Fuse | SPACE: Jump | UPx2: Fly | Z: Block | C: Charge', True, (50, 50, 50))
    instruction_2 = font.render('F: Punch | K: Kick | D: Kamehameha | X+S: Super Beam | Q/E: Special', True, (50, 50, 50))
    screen.blit(instruction_1, (WIDTH // 2 - instruction_1.get_width() // 2, 10))
    screen.blit(instruction_2, (WIDTH // 2 - instruction_2.get_width() // 2, 40))
