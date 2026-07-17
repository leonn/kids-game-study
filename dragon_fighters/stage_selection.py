"""Stage definitions, procedural rendering, and selection UI."""
import math
import sys
import pygame

from game_config import HEIGHT, WIDTH

MAPS = [
    {'name': 'City', 'sky': (103, 159, 205), 'ground': (87, 94, 103), 'accent': (218, 227, 235)},
    {'name': 'Grass Land', 'sky': (96, 181, 242), 'ground': (72, 151, 71), 'accent': (183, 224, 111)},
    {'name': 'Savana', 'sky': (242, 168, 84), 'ground': (183, 125, 54), 'accent': (246, 207, 103)},
    {'name': 'Ice', 'sky': (150, 219, 246), 'ground': (202, 239, 248), 'accent': (244, 253, 255)},
    {'name': 'Mountain', 'sky': (100, 161, 210), 'ground': (91, 102, 112), 'accent': (194, 207, 214)},
    {'name': 'Near a Volcano', 'sky': (102, 48, 49), 'ground': (55, 47, 48), 'accent': (255, 103, 35)},
    {'name': 'Destroyed City', 'sky': (113, 92, 93), 'ground': (82, 76, 75), 'accent': (255, 156, 61)},
    {'name': 'Cave Forest', 'sky': (23, 64, 56), 'ground': (44, 90, 61), 'accent': (124, 184, 80)},
    {'name': 'Space', 'sky': (13, 16, 44), 'ground': (55, 51, 88), 'accent': (151, 119, 245)},
    {'name': 'Rock Lands', 'sky': (201, 139, 92), 'ground': (132, 91, 62), 'accent': (230, 183, 124)},
]

class BattleMap:
    """A small procedural arena with persistent marks from blocked attacks."""
    def __init__(self, settings):
        self.settings = settings
        self.surface = pygame.Surface((WIDTH, HEIGHT))
        self.damage_marks = []
        self._draw_arena()

    def _draw_arena(self):
        sky = self.settings['sky']
        ground = self.settings['ground']
        accent = self.settings['accent']
        name = self.settings['name']
        self.surface.fill(sky)
        horizon = HEIGHT - 155
        pygame.draw.rect(self.surface, ground, (0, horizon, WIDTH, HEIGHT - horizon))

        if name in ('City', 'Destroyed City'):
            building_colors = [(59, 71, 86), (79, 88, 101), (48, 58, 69)]
            for index, x in enumerate(range(-20, WIDTH, 105)):
                height = 120 + (index % 4) * 45
                rect = pygame.Rect(x, horizon - height, 82, height)
                pygame.draw.rect(self.surface, building_colors[index % len(building_colors)], rect)
                for window_y in range(rect.top + 18, rect.bottom - 12, 24):
                    pygame.draw.rect(self.surface, accent, (rect.x + 15, window_y, 12, 8))
                    pygame.draw.rect(self.surface, accent, (rect.x + 49, window_y, 12, 8))
                if name == 'Destroyed City' and index % 2 == 0:
                    pygame.draw.polygon(self.surface, ground, [(rect.right - 30, rect.top), (rect.right, rect.top), (rect.right, rect.top + 55)])
                    pygame.draw.line(self.surface, (42, 40, 42), (rect.x + 20, rect.top + 40), (rect.right - 12, rect.bottom - 20), 5)
        elif name == 'Grass Land':
            pygame.draw.circle(self.surface, (241, 231, 142), (1040, 110), 48)
            for x in range(0, WIDTH, 90):
                pygame.draw.ellipse(self.surface, (45, 112, 62), (x, horizon - 50 - (x % 3) * 18, 180, 85))
        elif name == 'Savana':
            pygame.draw.circle(self.surface, (255, 223, 127), (1030, 130), 58)
            for x in range(90, WIDTH, 235):
                pygame.draw.rect(self.surface, (73, 65, 40), (x, horizon - 90, 12, 90))
                pygame.draw.ellipse(self.surface, (74, 103, 45), (x - 45, horizon - 135, 105, 55))
        elif name == 'Ice':
            for x in range(-50, WIDTH, 190):
                pygame.draw.polygon(self.surface, (228, 249, 255), [(x, horizon), (x + 85, horizon - 175), (x + 190, horizon)])
                pygame.draw.polygon(self.surface, (164, 215, 234), [(x + 85, horizon - 175), (x + 190, horizon), (x + 140, horizon)])
            for x in range(0, WIDTH, 230):
                pygame.draw.line(self.surface, (127, 193, 220), (x, horizon + 55), (x + 115, horizon + 85), 3)
        elif name == 'Mountain':
            for x in range(-170, WIDTH, 270):
                pygame.draw.polygon(self.surface, (73, 82, 94), [(x, horizon), (x + 145, horizon - 245), (x + 300, horizon)])
                pygame.draw.polygon(self.surface, accent, [(x + 145, horizon - 245), (x + 205, horizon - 145), (x + 105, horizon - 145)])
        elif name == 'Near a Volcano':
            pygame.draw.polygon(self.surface, (45, 40, 42), [(320, horizon), (565, horizon - 285), (800, horizon)])
            pygame.draw.polygon(self.surface, (31, 29, 31), [(500, horizon - 200), (565, horizon - 285), (635, horizon - 195)])
            for x in (420, 570, 690):
                pygame.draw.line(self.surface, accent, (x, horizon), (x + 80, horizon - 125), 7)
            for x in range(0, WIDTH, 170):
                pygame.draw.circle(self.surface, (128, 72, 60), (x + 45, 95 + (x % 4) * 12), 32)
        elif name == 'Cave Forest':
            for x in range(-40, WIDTH, 125):
                pygame.draw.polygon(self.surface, (17, 46, 42), [(x, 0), (x + 96, 0), (x + 62, horizon - 35), (x + 22, horizon - 5)])
                pygame.draw.line(self.surface, accent, (x + 46, horizon - 10), (x + 32, horizon - 115), 6)
                pygame.draw.circle(self.surface, (57, 112, 61), (x + 27, horizon - 132), 27)
        elif name == 'Space':
            for x in range(35, WIDTH, 97):
                y = 35 + (x * 37) % (horizon - 45)
                pygame.draw.circle(self.surface, (235, 241, 255), (x, y), 2 + (x % 3))
            pygame.draw.circle(self.surface, (82, 69, 162), (940, 165), 95)
            pygame.draw.circle(self.surface, (166, 135, 237), (910, 135), 18)
        elif name == 'Rock Lands':
            for x in range(-40, WIDTH, 145):
                pygame.draw.polygon(self.surface, (111, 74, 54), [(x, horizon), (x + 52, horizon - 140), (x + 134, horizon - 95), (x + 160, horizon)])
                pygame.draw.line(self.surface, accent, (x + 55, horizon - 130), (x + 88, horizon - 45), 3)

        pygame.draw.line(self.surface, accent, (0, horizon), (WIDTH, horizon), 3)

    def add_damage(self, position, amount):
        radius = max(18, min(48, int(amount * 2)))
        self.damage_marks.append((position[0], min(HEIGHT - 38, position[1] + 50), radius))
        if len(self.damage_marks) > 18:
            self.damage_marks.pop(0)

    def draw(self, screen):
        screen.blit(self.surface, (0, 0))
        for x, y, radius in self.damage_marks:
            pygame.draw.circle(screen, (38, 34, 34), (x, y), radius)
            pygame.draw.circle(screen, self.settings['ground'], (x, y), max(2, radius - 7))
            for angle in range(0, 360, 60):
                end_x = x + int(radius * 1.45 * math.cos(math.radians(angle)))
                end_y = y + int(radius * 1.45 * math.sin(math.radians(angle)))
                pygame.draw.line(screen, (43, 39, 38), (x, y), (end_x, end_y), 3)


def map_select_menu(screen, clock, font):
    """Return the selected map settings after an accessible two-column menu."""
    selected = 0
    columns = 2
    card_width, card_height = 420, 95
    gap_x, gap_y = 35, 18
    start_x = (WIDTH - (columns * card_width + gap_x)) // 2
    start_y = 125
    while True:
        screen.fill((18, 22, 32))
        title = font.render('CHOOSE YOUR MAP', True, (255, 225, 70))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 42))
        for index, settings in enumerate(MAPS):
            column = index % columns
            row = index // columns
            x = start_x + column * (card_width + gap_x)
            y = start_y + row * (card_height + gap_y)
            card = pygame.Rect(x, y, card_width, card_height)
            pygame.draw.rect(screen, settings['sky'], card, border_radius=10)
            pygame.draw.rect(screen, settings['ground'], (x, y + 60, card_width, 35), border_radius=10)
            pygame.draw.rect(screen, settings['accent'], card, 4 if index == selected else 1, border_radius=10)
            name = font.render(settings['name'].upper(), True, (255, 255, 255))
            screen.blit(name, (x + 20, y + 27))
        hint = font.render('Use arrows and ENTER', True, (190, 200, 215))
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 42))
        pygame.display.flip()
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected = (selected - 1) % len(MAPS)
                elif event.key == pygame.K_RIGHT:
                    selected = (selected + 1) % len(MAPS)
                elif event.key == pygame.K_UP:
                    selected = (selected - columns) % len(MAPS)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + columns) % len(MAPS)
                elif event.key == pygame.K_RETURN:
                    return MAPS[selected]
