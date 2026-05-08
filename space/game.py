try:
    import pygame, sys
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
        sys = None
from player import Player

class Game():
    def __init__(self):
        player_sprite = Player((screen_width/ 2, screen_height))
        self.player = pygame.sprite.GroupSingle(player_sprite)
    def run(self):
        self.player.update()
        self.player.draw(screen)


if __name__=="__main__":
    pygame.init()
    11





    
    screen_width=600
    screen_height=600
    screen=pygame.display.set_mode((screen_width,screen_height))
    clock = pygame.time.Clock()
    game = Game()


    while True:
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit()
                sys.exit()
        screen.fill((30,30,30))
        game.run()
        pygame.display.flip()
        clock.tick(60)
