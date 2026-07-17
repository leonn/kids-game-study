"""Small reusable visual effects."""
import pygame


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
