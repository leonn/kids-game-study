try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None

class Player(pygame.sprite.Sprite):
    def __init__ (self,pos):
        super().__init__()
        self.image = pygame.image.load('../graphics/player.png').convert_alpha()
        self.rect = self.image.get_rect(midbottom=pos)
        self.speed= 5
        
    def get_input(self):
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_RIGHT]:
           self.rect.x += self.speed 
        elif keys[pygame.K_LEFT]:
            self.rect.x -= self.speed

    def update(self):
        self.get_input()