COLS         = 10
WALL         = 1
EMPTY        = 0
BOX          = 2
BOX_ON_POINT = 3
PLAYER       = 8
POINT        = 9

class PlayerController:
    def __init__(self, model: list):
        self.model = model
        self.player_idx   = model.index(PLAYER)
        self.under_player = EMPTY
        self.history: list[tuple[int, int, list[int]]] = []

    def move(self, dx: int, dy: int) -> bool:
        """Move player. Returns True on win (all boxes on points)."""
        rows = len(self.model) // COLS
        col  = self.player_idx % COLS
        row  = self.player_idx // COLS

        new_col = col + dx
        new_row = row + dy

        if not (0 <= new_col < COLS and 0 <= new_row < rows):
            return False

        new_idx = new_row * COLS + new_col
        target  = self.model[new_idx]

        if target == WALL:
            return False

        # --- push box ---
        if target in (BOX, BOX_ON_POINT):
            box_col = new_col + dx
            box_row = new_row + dy

            if not (0 <= box_col < COLS and 0 <= box_row < rows):
                return False

            box_idx    = box_row * COLS + box_col
            box_target = self.model[box_idx]

            if box_target in (WALL, BOX, BOX_ON_POINT):
                return False

            # Sauvegarder l'état AVANT le déplacement (pour undo)
            self.history.append((
                self.player_idx,
                self.under_player,
                list(self.model),
            ))

            # place box
            self.model[box_idx] = BOX_ON_POINT if box_target == POINT else BOX

            # tile where box was: restore point if box was on one
            target = POINT if target == BOX_ON_POINT else EMPTY
        else:
            # Sauvegarder l'état AVANT le déplacement (pour undo)
            self.history.append((
                self.player_idx,
                self.under_player,
                list(self.model),
            ))

        # --- move player ---
        self.model[self.player_idx] = self.under_player
        self.under_player           = target
        self.model[new_idx]         = PLAYER
        self.player_idx             = new_idx

        return POINT not in self.model

    # ── Annuler le dernier mouvement ──────────────────────────────────
    def undo(self) -> bool:
        """
        Annule le dernier mouvement.
        Retourne True si un undo a été effectué, False si l'historique est vide.
        """
        if not self.history:
            return False

        prev_idx, prev_under, prev_model = self.history.pop()

        # Restaurer la grille complète
        for i in range(len(self.model)):
            self.model[i] = prev_model[i]

        self.player_idx   = prev_idx
        self.under_player = prev_under
        return True

    @property
    def move_count(self) -> int:
        """Nombre de coups joués (= taille de l'historique)."""
        return len(self.history)
