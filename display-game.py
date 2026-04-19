#!/usr/bin/env python3
"""
display-game.py -- Construction de l'interface graphique et lancement du jeu.

Ce script initialise Pygame et lance le menu de selection
(niveau + algorithme), puis la boucle de jeu.

Usage :
    python display-game.py
    python display-game.py --name Alice
"""
import argparse
from controller.game_controller import GameController


def main():
    parser = argparse.ArgumentParser(
        description="Auto Sokoban -- Interface graphique du jeu"
    )
    parser.add_argument(
        "--name", type=str, default="Joueur",
        help="Nom du joueur pour le classement (defaut : Joueur)"
    )
    args = parser.parse_args()

    print("Auto Sokoban")
    print(f"Joueur : {args.name}")
    print()

    game = GameController(player_name=args.name)
    game.main_loop()


if __name__ == "__main__":
    main()
