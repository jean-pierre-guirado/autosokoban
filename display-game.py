#!/usr/bin/env python3
"""
display-game.py – Construction de l'interface graphique et lancement du jeu.

Ce script initialise Pygame, charge le niveau sélectionné et lance
la boucle de jeu avec l'affichage graphique.

Usage :
    python display-game.py              → Lance le niveau 1
    python display-game.py --level 2    → Lance le niveau 2
    python display-game.py --name Alice → Jouer sous le pseudo "Alice"
"""
import argparse
from models import LEVELS
from controller.game_controller import GameController


def main():
    parser = argparse.ArgumentParser(
        description="Auto Sokoban – Interface graphique du jeu"
    )
    parser.add_argument(
        "--level", type=int, default=1,
        help="Numéro du niveau à jouer (défaut : 1)"
    )
    parser.add_argument(
        "--name", type=str, default="Joueur",
        help="Nom du joueur pour le classement (défaut : Joueur)"
    )
    args = parser.parse_args()

    if args.level not in LEVELS:
        print(f"Erreur : le niveau {args.level} n'existe pas.")
        print(f"Niveaux disponibles : {list(LEVELS.keys())}")
        return

    level_info = LEVELS[args.level]
    print(f"Lancement de : {level_info['name']}")
    print(f"Joueur : {args.name}")
    print()
    print("Contrôles :")
    print("  Flèches / WASD  → Déplacer le personnage")
    print("  [ESPACE]         → Résolution automatique (BFS)")
    print("  [U]              → Annuler le dernier coup")
    print("  [R]              → Réinitialiser la partie")
    print("  [ÉCHAP]          → Quitter")
    print()

    game = GameController(
        model=level_info["data"],
        level_id=args.level,
        player_name=args.name
    )
    game.main_loop()


if __name__ == "__main__":
    main()
