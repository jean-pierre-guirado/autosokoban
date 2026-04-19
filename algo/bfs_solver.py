"""
Solveur Sokoban par recherche en largeur (BFS).

L'etat du jeu est represente par :
    (position_joueur, frozenset(positions_des_boites))

Le BFS explore tous les etats accessibles niveau par niveau,
garantissant de trouver la solution optimale (nombre minimal de coups).
Modifie pour etre un generateur afin d'animer l'exploration (Live Solve).
"""

from collections import deque

# ── Constantes (identiques a celles du reste du projet) ──────────────
COLS         = 10
WALL         = 1
EMPTY        = 0
BOX          = 2
BOX_ON_POINT = 3
PLAYER       = 8
POINT        = 9

# Directions : (dx, dy)
DIRECTIONS = [
    ( 0, -1),   # UP
    ( 0,  1),   # DOWN
    (-1,  0),   # LEFT
    ( 1,  0),   # RIGHT
]
DIR_NAMES = ["UP", "DOWN", "LEFT", "RIGHT"]


# ── Extraction de l'etat initial ─────────────────────────────────────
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

    if player is None:
        raise ValueError("Aucun joueur (valeur 8) trouve dans le niveau.")
    # if len(boxes) != len(targets):  # Enleve pour le fun/tests

    return walls, targets, boxes, player, rows


# ── Detection simple de deadlocks ────────────────────────────────────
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


# ── Algorithme BFS (Generateur pour Live Solve) ──────────────────────
def bfs_solve(level: list[int], yield_every: int = 15):
    """
    Resout un niveau Sokoban par BFS. Generateur qui renvoie des etats.
    
    Yields:
        {"status": "exploring", "state": (pos, frozenboxes), "visited": int}
        {"status": "success", "path": list[str], "visited": int}
        {"status": "failed", "visited": int}
    """
    walls, targets, boxes, player, rows = _parse_level(level)
    dead_squares = _build_dead_squares(walls, targets, rows)

    initial_state = (player, frozenset(boxes))

    queue: deque[tuple[tuple[int, frozenset[int]], list[str]]] = deque()
    queue.append((initial_state, []))

    visited: set[tuple[int, frozenset[int]]] = {initial_state}
    count = 0

    while queue:
        (pos, boxes_frozen), path = queue.popleft()
        
        # Rend la main regulierement pour ne pas figer l'interface et animer
        count += 1
        if count % yield_every == 0:
            yield {"status": "exploring", "state": (pos, boxes_frozen), "visited": len(visited)}

        col = pos % COLS
        row = pos // COLS

        for i, (dx, dy) in enumerate(DIRECTIONS):
            new_col = col + dx
            new_row = row + dy

            # Hors limites ?
            if not (0 <= new_col < COLS and 0 <= new_row < rows):
                continue

            new_idx = new_row * COLS + new_col

            # Mur ?
            if new_idx in walls:
                continue

            new_boxes = boxes_frozen

            # Poussee de boite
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

            # Victoire ?
            if targets <= new_boxes:
                yield {"status": "success", "path": new_path, "visited": len(visited), "state": new_state}
                return

            queue.append((new_state, new_path))

    yield {"status": "failed", "visited": len(visited)}


# ── Utilitaire : reconstruire la grille apres application d'un chemin ─
def apply_solution(level: list[int], solution: list[str]) -> list[int]:
    """Applique une sequence de mouvements a un niveau et retourne la grille finale."""
    from algo.dfs_solver import COLS, DIR_NAMES, DIRECTIONS
    
    warnings_suppressed = True  # juste pour eviter les unused imports
    _, targets, boxes, player, rows = _parse_level(level)
    boxes = set(boxes)

    dir_map = {name: d for name, d in zip(DIR_NAMES, DIRECTIONS)}

    for move in solution:
        dx, dy = dir_map[move]
        col = player % COLS
        row = player // COLS
        new_col = col + dx
        new_row = row + dy
        new_idx = new_row * COLS + new_col

        if new_idx in boxes:
            box_new_idx = (new_row + dy) * COLS + (new_col + dx)
            boxes.remove(new_idx)
            boxes.add(box_new_idx)

        player = new_idx

    result = [EMPTY] * len(level)
    for idx, tile in enumerate(level):
        if tile == WALL:
            result[idx] = WALL
    for t in targets:
        if t not in boxes and t != player:
            result[t] = POINT
    for b in boxes:
        result[b] = BOX_ON_POINT if b in targets else BOX
    result[player] = PLAYER

    return result


# ── Consommateur synchrone pour la CLI ───────────────────────────────
def bfs_solve_sync(level: list[int]) -> list[str] | None:
    """Wrapper pour consommer tout le generateur silencieusement et renvoyer la solution."""
    for step in bfs_solve(level, yield_every=1000000): # eviter trop de yields
        if step["status"] == "success":
            return step["path"]
        elif step["status"] == "failed":
            return None
    return None

if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from models import LEVEL_1

    print("Resolution du niveau 1 en cours…")
    sol = bfs_solve_sync(LEVEL_1)
    if sol:
        print(f"Solution : {' -> '.join(sol)}")
    else:
        print("Pas de solution !")
