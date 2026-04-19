"""
Solveur Sokoban par A* (A-Star).
Modifie pour etre un generateur pour l'animation (Live Solve).
"""
import heapq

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

def _heuristic(boxes: frozenset[int], targets: set[int]) -> int:
    total = 0
    target_list = list(targets)
    for box_idx in boxes:
        box_col = box_idx % COLS
        box_row = box_idx // COLS
        min_dist = float('inf')
        for target_idx in target_list:
            target_col = target_idx % COLS
            target_row = target_idx // COLS
            dist = abs(box_col - target_col) + abs(box_row - target_row)
            if dist < min_dist:
                min_dist = dist
        total += min_dist
    return total

# ── Algorithme A* (Generateur) ───────────────────────────────────────
def astar_solve(level: list[int], yield_every: int = 15):
    walls, targets, boxes, player, rows = _parse_level(level)
    dead_squares = _build_dead_squares(walls, targets, rows)

    initial_boxes = frozenset(boxes)
    initial_state = (player, initial_boxes)
    h0 = _heuristic(initial_boxes, targets)

    counter = 0
    open_list: list[tuple[int, int, tuple[int, frozenset[int]], list[str]]] = []
    heapq.heappush(open_list, (h0, counter, initial_state, []))

    g_scores: dict[tuple[int, frozenset[int]], int] = {initial_state: 0}
    loops = 0

    while open_list:
        f, _, (pos, boxes_frozen), path = heapq.heappop(open_list)
        
        loops += 1
        if loops % yield_every == 0:
            yield {"status": "exploring", "state": (pos, boxes_frozen), "visited": len(g_scores)}

        g = len(path)
        current_state = (pos, boxes_frozen)
        if g > g_scores.get(current_state, float('inf')):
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
            new_g = g + 1

            if new_g >= g_scores.get(new_state, float('inf')):
                continue

            g_scores[new_state] = new_g
            new_path = path + [DIR_NAMES[i]]

            if targets <= new_boxes:
                yield {"status": "success", "path": new_path, "visited": len(g_scores), "state": new_state}
                return

            new_h = _heuristic(new_boxes, targets)
            new_f = new_g + new_h
            counter += 1
            heapq.heappush(open_list, (new_f, counter, new_state, new_path))

    yield {"status": "failed", "visited": len(g_scores)}

def astar_solve_sync(level: list[int]) -> list[str] | None:
    for step in astar_solve(level, yield_every=1000000):
        if step["status"] == "success":
            return step["path"]
        elif step["status"] == "failed":
            return None
    return None
