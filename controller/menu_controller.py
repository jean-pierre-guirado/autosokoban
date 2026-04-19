"""
MenuController -- Logique backend du menu principal.

Gere la selection de niveau, le choix de l'algorithme
et l'acces au classement.
"""
from models import LEVELS
from models.score_manager import get_leaderboard, get_best_score
from algo import ALGORITHMS


class MenuController:
    def __init__(self):
        self.levels = LEVELS
        self.selected_level: int = 1
        self.selected_algo: str = "BFS"

    # ── Catalogue de niveaux ─────────────────────────────────────────
    def get_available_levels(self) -> list[dict]:
        """
        Retourne la liste des niveaux disponibles avec leurs infos
        et leur meilleur score enregistre.
        """
        result = []
        for level_id, info in self.levels.items():
            best = get_best_score(level_id)
            result.append({
                "id":   level_id,
                "name": info["name"],
                "best_moves": best["moves"] if best else None,
                "best_time":  best["time_seconds"] if best else None,
            })
        return result

    def select_level(self, level_id: int) -> list[int] | None:
        if level_id not in self.levels:
            print(f"[Menu] Niveau {level_id} inconnu.")
            return None
        self.selected_level = level_id
        return list(self.levels[level_id]["data"])

    def get_selected_level_id(self) -> int:
        return self.selected_level

    def get_selected_level_data(self) -> list[int]:
        return list(self.levels[self.selected_level]["data"])

    # ── Catalogue d'algorithmes ──────────────────────────────────────
    def get_available_algorithms(self) -> list[dict]:
        """Retourne la liste des algorithmes disponibles."""
        result = []
        for key, info in ALGORITHMS.items():
            result.append({
                "key":         key,
                "name":        info["name"],
                "description": info["description"],
            })
        return result

    def select_algorithm(self, algo_key: str) -> bool:
        """Selectionne un algorithme par sa cle. Retourne True si valide."""
        if algo_key not in ALGORITHMS:
            print(f"[Menu] Algorithme '{algo_key}' inconnu.")
            return False
        self.selected_algo = algo_key
        return True

    def get_selected_algorithm_key(self) -> str:
        return self.selected_algo

    def get_selected_solver(self):
        """Retourne la fonction de resolution selectionnee."""
        return ALGORITHMS[self.selected_algo]["solver"]

    # ── Classement ───────────────────────────────────────────────────
    def get_level_leaderboard(self, level_id: int, limit: int = 10) -> list[dict]:
        return get_leaderboard(level_id=level_id, limit=limit)

    def get_global_leaderboard(self, limit: int = 10) -> list[dict]:
        return get_leaderboard(level_id=None, limit=limit)

    def print_leaderboard(self, level_id: int | None = None):
        """Affiche le classement dans la console."""
        scores = get_leaderboard(level_id=level_id)
        if not scores:
            print("Aucun score enregistre.")
            return

        title = f"Classement Niveau {level_id}" if level_id else "Classement Global"
        print(f"\n{'='*50}")
        print(f"  {title}")
        print(f"{'='*50}")
        print(f"  {'#':<4} {'Joueur':<15} {'Niv.':<6} {'Coups':<8} {'Temps':<10}")
        print(f"  {'-'*43}")
        for i, s in enumerate(scores, 1):
            mins = int(s['time_seconds']) // 60
            secs = int(s['time_seconds']) % 60
            print(f"  {i:<4} {s['player_name']:<15} {s['level_id']:<6} "
                  f"{s['moves']:<8} {mins:02d}:{secs:02d}")
        print()
