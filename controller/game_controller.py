import pygame
from view import load_textures, draw_level
from controller.player_controller import PlayerController

MOVE_KEYS = {
    pygame.K_UP:    ( 0, -1),
    pygame.K_DOWN:  ( 0,  1),
    pygame.K_LEFT:  (-1,  0),
    pygame.K_RIGHT: ( 1,  0),
    pygame.K_w:     ( 0, -1),
    pygame.K_s:     ( 0,  1),
    pygame.K_a:     (-1,  0),
    pygame.K_d:     ( 1,  0),
}

class GameController:
    def __init__(self, model):
        self.model = list(model)   # mutable copy
        self.screen: pygame.Surface = None
        self.player = PlayerController(self.model)
        self.main_loop()

    def main_loop(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("Sokoban Game")
        load_textures()
        clock = pygame.time.Clock()

        won = False
        font = pygame.font.SysFont(None, 80)

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN and not won:
                    if event.key in MOVE_KEYS:
                        dx, dy = MOVE_KEYS[event.key]
                        won = self.player.move(dx, dy)

            self.screen.fill((30, 30, 30))
            draw_level(self.screen, self.model)

            if won:
                text = font.render("YOU WIN!", True, (255, 220, 0))
                rect = text.get_rect(center=(self.screen.get_width() // 2,
                                             self.screen.get_height() // 2))
                self.screen.blit(text, rect)

            pygame.display.flip()
            clock.tick(60)

    def start_game(self):
        pass

    def set_up_game(self):
        pass
