import pygame

class GameController:
    def __init__(self, model):
        self.model = model
        self.screen: pygame.Surface = None
        self.main_loop()
        
    def main_loop(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("Sokoban Game")
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return  
                else:
                    self.screen.fill("blue")
            pygame.display.flip()  
        pass

    def start_game(self):
        pass
    
    def set_up_game(self):
        pygame.display.set_caption("Sokoban Game")
        window_size = (800, 600)
        screen = pygame.display.set_mode(window_size)
        
        pass
    