"""
Solveur Sokoban par recherche en profondeur (DFS).
Modifie pour etre un generateur pour l'animation (Live Solve).
"""

# ── Constantes ───────────────────────────────────────────────────────
COLS         = 10
WALL         = 1
EMPTY        = 0
BOX          = 2
BOX_ON_POINT = 3
PLAYER       = 8
POINT        = 9

DIRECTIONS = [
    ( 0, -1),   # UP
    ( 0,  1),   # DOWN
    (-1,  0),   # LEFT
    ( 1,  0),   # RIGHT
]
DIR_NAMES = ["UP", "DOWN", "LEFT", "RIGHT"]

MAX_DEPTH = 200

def _parse_level(level: list[int]):
    rows = len(level) // COLS
    walls:   set[int] = set()
    targets: set[int] = set()
    boxes:   set[int] = set()
    player:  int | None = None

    for idx, tile in enumerate(level):
        if tile == WALL:
            walls.add(idx)
        elif tile == POINT:
            targets.add(idx)
        elif tile == BOX:
            boxes.add(idx)
        elif tile == BOX_ON_POINT:
            boxes.add(idx)
            targets.add(idx)
        elif tile == PLAYER:
            player = idx

    return walls, targets, boxes, player, rows

def _build_dead_squares(walls: set[int], targets: set[int], rows: int) -> set[int]:
    dead: set[int] = set()
    for idx in range(COLS * rows):
        if idx in walls or idx in targets:
            continue
        col = idx % COLS
        row = idx // COLS
        blocked_up    = (row == 0)        or ((row - 1) * COLS + col) in walls
        blocked_down  = (row == rows - 1) or ((row + 1) * COLS + col) in walls
        blocked_left  = (col == 0)        or (row * COLS + col - 1)   in walls
        blocked_right = (col == COLS - 1) or (row * COLS + col + 1)   in walls
        if (blocked_up or blocked_down) and (blocked_left or blocked_right):
            dead.add(idx)
    return dead

# ── Algorithme DFS (Generateur) ──────────────────────────────────────
def dfs_solve(level: list[int], max_depth: int = MAX_DEPTH, yield_every: int = 15):
    walls, targets, boxes, player, rows = _parse_level(level)
    dead_squares = _build_dead_squares(walls, targets, rows)

    initial_state = (player, frozenset(boxes))
    stack: list[tuple[tuple[int, frozenset[int]], list[str]]] = []
    stack.append((initial_state, []))

    visited: set[tuple[int, frozenset[int]]] = {initial_state}
    count = 0

    while stack:
        (pos, boxes_frozen), path = stack.pop()
        
        count += 1
        if count % yield_every == 0:
            yield {"status": "exploring", "state": (pos, boxes_frozen), "visited": len(visited)}

        if len(path) >= max_depth:
            continue

        col = pos % COLS
        row = pos // COLS

        for i, (dx, dy) in enumerate(DIRECTIONS):
            new_col = col + dx
            new_row = row + dy

            if not (0 <= new_col < COLS and 0 <= new_row < rows):
                continue
            new_idx = new_row * COLS + new_col
            if new_idx in walls:
                continue

            new_boxes = boxes_frozen

            if new_idx in boxes_frozen:
                box_col = new_col + dx
                box_row = new_row + dy
                if not (0 <= box_col < COLS and 0 <= box_row < rows):
                    continue
                box_new_idx = box_row * COLS + box_col
                if box_new_idx in walls or box_new_idx in boxes_frozen:
                    continue
                if box_new_idx in dead_squares:
                    continue
                new_boxes = boxes_frozen - {new_idx} | {box_new_idx}

            new_state = (new_idx, new_boxes)
            if new_state in visited:
                continue

            visited.add(new_state)
            new_path = path + [DIR_NAMES[i]]

            if targets <= new_boxes:
                yield {"status": "success", "path": new_path, "visited": len(visited), "state": new_state}
                return

            stack.append((new_state, new_path))

    yield {"status": "failed", "visited": len(visited)}

def dfs_solve_sync(level: list[int]) -> list[str] | None:
    for step in dfs_solve(level, yield_every=1000000):
        if step["status"] == "success":
            return step["path"]
        elif step["status"] == "failed":
            return None
    return None
