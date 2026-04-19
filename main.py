"""
main.py – Point d'entrée principal du projet Auto Sokoban.

Permet d'appeler les différentes méthodes et de lancer le jeu depuis la console.
Usage :
    python main.py              → Lance le jeu en mode interactif (niveau 1)
    python main.py --level 2    → Lance le niveau 2
    python main.py --solve 1    → Résout le niveau 1 et affiche la solution
    python main.py --scores     → Affiche le classement
"""
import argparse
from models import LEVELS
from algo import bfs_solve_sync, apply_solution
from controller.menu_controller import MenuController


def run_game(level_id: int, player_name: str):
    """Lance le jeu en mode interactif avec Pygame."""
    from controller.game_controller import GameController

    menu = MenuController()
    level_data = menu.select_level(level_id)

    if level_data is None:
        print(f"Erreur : niveau {level_id} introuvable.")
        return

    print(f"Lancement de : {LEVELS[level_id]['name']}")
    game = GameController(level_data, level_id=level_id, player_name=player_name)
    game.main_loop()


def run_solver(level_id: int):
    """Résout un niveau via BFS et affiche la solution dans la console."""
    if level_id not in LEVELS:
        print(f"Erreur : le niveau {level_id} n'existe pas.")
        print(f"Niveaux disponibles : {list(LEVELS.keys())}")
        return

    level_data = LEVELS[level_id]["data"]
    print(f"Résolution du {LEVELS[level_id]['name']} par BFS...")
    print()

    solution = bfs_solve_sync(level_data)

    if solution:
        print(f"Solution trouvée en {len(solution)} coups :")
        print(" -> ".join(solution))
    else:
        print("Aucune solution trouvée.")


def show_scores(level_id: int | None = None):
    """Affiche le classement enregistré en base de données."""
    menu = MenuController()
    menu.print_leaderboard(level_id)


def main():
    parser = argparse.ArgumentParser(
        description="Auto Sokoban – Jeu de Sokoban avec résolution automatique BFS"
    )
    parser.add_argument(
        "--level", type=int, default=1,
        help="Numéro du niveau à jouer (défaut : 1)"
    )
    parser.add_argument(
        "--solve", type=int, default=None, metavar="N",
        help="Résoudre le niveau N par BFS sans lancer l'interface"
    )
    parser.add_argument(
        "--scores", action="store_true",
        help="Afficher le classement des scores"
    )
    parser.add_argument(
        "--name", type=str, default="Joueur",
        help="Nom du joueur pour le classement (défaut : Joueur)"
    )
    parser.add_argument(
        "--list-levels", action="store_true",
        help="Lister les niveaux disponibles"
    )

    args = parser.parse_args()

    # Lister les niveaux
    if args.list_levels:
        print("\nNiveaux disponibles :")
        for lid, info in LEVELS.items():
            print(f"  {lid}. {info['name']}")
        print()
        return

    # Afficher les scores
    if args.scores:
        show_scores()
        return

    # Résoudre un niveau par BFS
    if args.solve is not None:
        run_solver(args.solve)
        return

    # Lancer le jeu
    run_game(args.level, args.name)


if __name__ == "__main__":
    main()