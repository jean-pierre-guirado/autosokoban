"""
Solveur Sokoban par recherche en largeur (BFS).

L'état du jeu est représenté par :
    (position_joueur, frozenset(positions_des_boîtes))

Le BFS explore tous les états accessibles niveau par niveau,
garantissant de trouver la solution optimale (nombre minimal de coups).
"""

from collections import deque

# ── Constantes (identiques à celles du reste du projet) ──────────────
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


# ── Extraction de l'état initial ─────────────────────────────────────
def _parse_level(level: list[int]):
    """
    Analyse la grille et retourne :
        walls    – ensemble des indices de murs
        targets  – ensemble des indices de cibles
        boxes    – ensemble des indices de boîtes
        player   – indice du joueur
        rows     – nombre de lignes
    """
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
        raise ValueError("Aucun joueur (valeur 8) trouvé dans le niveau.")
    if len(boxes) == 0:
        raise ValueError("Aucune boîte (valeur 2 ou 3) trouvée dans le niveau.")
    if len(targets) == 0:
        raise ValueError("Aucune cible (valeur 9 ou 3) trouvée dans le niveau.")
    if len(boxes) != len(targets):
        raise ValueError(
            f"Nombre de boîtes ({len(boxes)}) ≠ nombre de cibles ({len(targets)})."
        )

    return walls, targets, boxes, player, rows


# ── Détection simple de deadlocks ────────────────────────────────────
def _build_dead_squares(walls: set[int], targets: set[int], rows: int) -> set[int]:
    """
    Pré-calcule les « cases mortes » : cases non-cibles où une boîte
    serait bloquée de façon irréversible (coin formé par deux murs).

    Cela permet d'élaguer très tôt les branches sans issue.
    """
    dead: set[int] = set()

    for idx in range(COLS * rows):
        if idx in walls or idx in targets:
            continue

        col = idx % COLS
        row = idx // COLS

        # Vérifie si la case forme un coin avec des murs
        blocked_up    = (row == 0)        or ((row - 1) * COLS + col) in walls
        blocked_down  = (row == rows - 1) or ((row + 1) * COLS + col) in walls
        blocked_left  = (col == 0)        or (row * COLS + col - 1)   in walls
        blocked_right = (col == COLS - 1) or (row * COLS + col + 1)   in walls

        # Coin = bloqué dans les deux axes
        if (blocked_up or blocked_down) and (blocked_left or blocked_right):
            dead.add(idx)

    return dead


# ── Algorithme BFS ───────────────────────────────────────────────────
def bfs_solve(level: list[int]) -> list[str] | None:
    """
    Résout un niveau Sokoban par BFS.

    Args:
        level: liste plate représentant la grille du niveau.

    Returns:
        Liste ordonnée de directions ("UP", "DOWN", "LEFT", "RIGHT")
        menant à la solution, ou None si aucune solution n'existe.
    """
    walls, targets, boxes, player, rows = _parse_level(level)
    dead_squares = _build_dead_squares(walls, targets, rows)

    initial_state = (player, frozenset(boxes))

    # file d'attente : chaque élément = (état, chemin)
    queue: deque[tuple[tuple[int, frozenset[int]], list[str]]] = deque()
    queue.append((initial_state, []))

    visited: set[tuple[int, frozenset[int]]] = {initial_state}

    while queue:
        (pos, boxes_frozen), path = queue.popleft()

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

            # ─── Poussée de boîte ───
            if new_idx in boxes_frozen:
                box_col = new_col + dx
                box_row = new_row + dy

                # Boîte sortirait de la grille ?
                if not (0 <= box_col < COLS and 0 <= box_row < rows):
                    continue

                box_new_idx = box_row * COLS + box_col

                # Destination de la boîte bloquée ?
                if box_new_idx in walls or box_new_idx in boxes_frozen:
                    continue

                # Deadlock : boîte poussée sur une case morte
                if box_new_idx in dead_squares:
                    continue

                # Créer le nouvel ensemble de boîtes
                new_boxes = boxes_frozen - {new_idx} | {box_new_idx}

            # ─── Nouvel état ───
            new_state = (new_idx, new_boxes)

            if new_state in visited:
                continue

            visited.add(new_state)
            new_path = path + [DIR_NAMES[i]]

            # Victoire ?  Toutes les cibles sont couvertes.
            if targets <= new_boxes:
                print(f"[BFS] Solution trouvée en {len(new_path)} coups "
                      f"({len(visited)} états explorés).")
                return new_path

            queue.append((new_state, new_path))

    print(f"[BFS] Aucune solution trouvée ({len(visited)} états explorés).")
    return None


# ── Utilitaire : reconstruire la grille après application d'un chemin ─
def apply_solution(level: list[int], solution: list[str]) -> list[int]:
    """
    Applique une séquence de mouvements à un niveau et retourne
    la grille finale. Utile pour vérifier la solution.
    """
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

    # Reconstruire la grille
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


# ── Point d'entrée direct (pour tests) ──────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from models import LEVEL_1

    print("Résolution du niveau 1 en cours…")
    solution = bfs_solve(LEVEL_1)

    if solution:
        print(f"Solution : {' → '.join(solution)}")
    else:
        print("Pas de solution !")
