"""Fighter selection menu and menu sprite preview loading."""
import sys
import pygame

from game_config import ASSET_DIR, HEIGHT, WIDTH
from player_animation import ANIM_STATES


def char_select_menu(screen, clock, font, characters, title_text='CHOOSE YOUR FIGHTER'):
    """Return the index of a fighter chosen with Left/Right and Enter."""
    selected = 0
    menu_animations = []
    for char in characters:
        name = char['name'].lower().replace(' ', '_')
        frames = []
        for frame_index in range(ANIM_STATES['idle']):
            path = ASSET_DIR / f"{name}_base_idle_{frame_index}.png"
            if path.exists():
                image = pygame.image.load(path).convert_alpha()
            else:
                image = pygame.Surface((80, 80))
                image.fill(char['color'])
            frames.append(image)
        menu_animations.append(frames)

    cell_size = 100
    start_x = WIDTH // 2 - (len(characters) * cell_size) // 2
    while True:
        screen.fill((30, 30, 30))
        current_frame = (pygame.time.get_ticks() // 300) % ANIM_STATES['idle']
        title = font.render(title_text, True, (255, 255, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))
        for index, char in enumerate(characters):
            x = start_x + index * cell_size
            y = 150
            if index == selected:
                pygame.draw.rect(screen, (255, 255, 255), (x - 5, y - 5, 90, 90), 4)
            screen.blit(menu_animations[index][current_frame], (x, y))

        selected_char = characters[selected]
        preview = pygame.transform.scale(menu_animations[selected][current_frame], (160, 160))
        screen.blit(preview, (WIDTH // 2 - 80, 300))
        name = font.render(selected_char['name'].upper(), True, (255, 255, 255))
        screen.blit(name, (WIDTH // 2 - name.get_width() // 2, 480))
        hint = font.render('Use Arrows and ENTER', True, (150, 150, 150))
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 40))
        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected = (selected - 1) % len(characters)
                elif event.key == pygame.K_RIGHT:
                    selected = (selected + 1) % len(characters)
                elif event.key == pygame.K_RETURN:
                    return selected
