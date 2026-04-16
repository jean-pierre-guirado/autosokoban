import pygame
import os

TILE_SIZE = 64

# Tile values
EMPTY  = 0
WALL   = 1
BOX          = 2
BOX_ON_POINT = 3
PLAYER       = 8
POINT        = 9

TEXTURES_PATH = os.path.join(os.path.dirname(__file__), '..', 'src', 'textures')

_textures: dict[int, pygame.Surface] = {}

def load_textures():
    files = {
        PLAYER: 'player.png',
        BOX:    'box.png',
        POINT:  'point.png',
        EMPTY:  'grass.png'
    }
    for tile_id, filename in files.items():
        path = os.path.join(TEXTURES_PATH, filename)
        img = pygame.image.load(path).convert_alpha()
        _textures[tile_id] = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))

def draw_level(screen: pygame.Surface, level: list[int]):
    cols = 10
    rows = len(level) // cols

    map_w = cols * TILE_SIZE
    map_h = rows * TILE_SIZE
    offset_x = (screen.get_width()  - map_w) // 2
    offset_y = (screen.get_height() - map_h) // 2

    for idx, tile in enumerate(level):
        col = idx % cols
        row = idx // cols
        x = offset_x + col * TILE_SIZE
        y = offset_y + row * TILE_SIZE
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

        if tile == WALL:
            pygame.draw.rect(screen, (0, 0, 200), rect)
        elif tile == EMPTY:
            screen.blit(_textures[EMPTY], rect)
        elif tile == BOX_ON_POINT:
            # grass + box (point is hidden under the box)
            screen.blit(_textures[EMPTY], rect)
            screen.blit(_textures[BOX], rect)
        elif tile in _textures:
            # grass base, then the tile texture on top
            screen.blit(_textures[EMPTY], rect)
            screen.blit(_textures[tile], rect)
        else:
            screen.blit(_textures[EMPTY], rect)
