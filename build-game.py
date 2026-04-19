#!/usr/bin/env python3
"""
build-game.py – Construction et vérification du projet Auto Sokoban.

Ce script vérifie que l'environnement est correctement configuré :
  1. Vérifie les dépendances Python (pygame).
  2. Vérifie la présence des ressources (textures).
  3. Initialise la base de données des scores.
  4. Valide que tous les niveaux sont chargés sans erreur.
  5. Teste que le solveur BFS fonctionne sur chaque niveau.
"""
import sys
import os
import subprocess


def check_python_version():
    """Vérifie la version de Python."""
    print(f"[CHECK] Python : {sys.version}")
    if sys.version_info < (3, 10):
        print("[ATTENTION] Python 3.10+ est recommandé pour ce projet.")
    else:
        print("[OK] Version de Python compatible.")


def check_pygame():
    """Vérifie que Pygame est installé, sinon l'installe."""
    try:
        import pygame
        print(f"[OK] Pygame installé (version : {pygame.__version__}).")
    except ImportError:
        print("[INFO] Pygame n'est pas installé. Installation en cours...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
            print("[OK] Pygame installé avec succès.")
        except Exception as e:
            print(f"[ERREUR] Impossible d'installer Pygame : {e}")
            print("   → Exécutez manuellement : pip install pygame")
            sys.exit(1)


def check_textures():
    """Vérifie la présence des fichiers de textures."""
    textures_dir = os.path.join(os.path.dirname(__file__), "src", "textures")
    required_files = ["player.png", "box.png", "point.png", "grass.png"]

    if not os.path.isdir(textures_dir):
        print(f"[ERREUR] Dossier de textures introuvable : {textures_dir}")
        return False

    all_ok = True
    for f in required_files:
        path = os.path.join(textures_dir, f)
        if os.path.isfile(path):
            print(f"[OK] Texture trouvée : {f}")
        else:
            print(f"[MANQUANT] Texture manquante : {f}")
            all_ok = False
    return all_ok


def init_database():
    """Initialise la base de données des scores."""
    try:
        from models.score_manager import init_db
        init_db()
        print("[OK] Base de données des scores initialisée.")
    except Exception as e:
        print(f"[ERREUR] Initialisation de la BDD : {e}")


def validate_levels():
    """Charge et valide chaque niveau du catalogue."""
    try:
        from models import LEVELS
        print(f"[OK] {len(LEVELS)} niveau(x) chargé(s) :")
        for lid, info in LEVELS.items():
            data = info["data"]
            nb_boxes = data.count(2) + data.count(3)
            nb_targets = data.count(9) + data.count(3)
            has_player = 8 in data
            status = "OK" if (nb_boxes == nb_targets and has_player) else "FAIL"
            print(f"    [{status}] Niveau {lid} : {info['name']} "
                f"({nb_boxes} caisse(s), {nb_targets} cible(s))")
    except Exception as e:
        print(f"[ERREUR] Chargement des niveaux : {e}")


def test_solver():
    """Teste le solveur BFS sur chaque niveau."""
    try:
        from models import LEVELS
        from algo import bfs_solve_sync
        print("\n[TEST] Vérification du solveur BFS...")
        for lid, info in LEVELS.items():
            solution = bfs_solve_sync(info["data"])
            if solution:
                print(f"    [OK] Niveau {lid} : solution en {len(solution)} coups")
            else:
                print(f"    [ATTENTION] Niveau {lid} : aucune solution trouvée")
    except Exception as e:
        print(f"[ERREUR] Test du solveur : {e}")


def main():
    print("=" * 55)
    print("   AUTO SOKOBAN – Construction et vérification")
    print("=" * 55)
    print()

    check_python_version()
    print()
    check_pygame()
    print()
    check_textures()
    print()
    init_database()
    print()
    validate_levels()
    test_solver()

    print()
    print("=" * 55)
    print("  Build terminé ! Pour lancer le jeu :")
    print("    python display-game.py")
    print("  Ou via main.py :")
    print("    python main.py --level 1")
    print("=" * 55)


if __name__ == "__main__":
    main()
