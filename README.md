# Auto Sokoban

Jeu de Sokoban développé en Python avec **Pygame**, intégrant un mode de jeu manuel et un système de **résolution automatique** utilisant l'algorithme **BFS** (Breadth-First Search).

## Contexte

Le Sokoban est un casse-tête où le joueur doit pousser des caisses vers des emplacements cibles sur une grille. Ce projet implémente :
- Un moteur de jeu complet (déplacements, poussée de caisses, détection de victoire)
- Un solveur intelligent qui trouve la solution optimale (nombre minimum de coups)
- Un système de classement persistant en base de données SQLite

## Prérequis

- **Python 3.10+**
- **Pygame** (`pip install pygame`)

## Installation

```bash
# Cloner le repository
git clone https://github.com/votre-utilisateur/auto-sokoban.git
cd auto-sokoban

# Vérifier l'environnement et installer les dépendances
python build-game.py
```

## Utilisation

### Lancer le jeu (interface graphique)

```bash
python display-game.py                 # Niveau 1 par défaut
python display-game.py --level 2       # Niveau 2
python display-game.py --name Alice    # Jouer sous le pseudo "Alice"
```

### Via le script principal

```bash
python main.py                         # Lancer le jeu (niveau 1)
python main.py --level 3               # Lancer le niveau 3
python main.py --solve 1               # Résoudre le niveau 1 par BFS (console)
python main.py --scores                # Afficher le classement
python main.py --list-levels           # Lister les niveaux disponibles
```

### Contrôles en jeu

| Touche | Action |
|--------|--------|
| Flèches / WASD | Déplacer le personnage |
| `ESPACE` | Lancer / arrêter la résolution automatique |
| `U` | Annuler le dernier coup (undo) |
| `R` | Réinitialiser la partie |
| `ÉCHAP` | Quitter le jeu |

## Architecture du projet

```
auto-sokoban/
├── main.py                 # Point d'entrée principal
├── build-game.py           # Construction et vérification du projet
├── display-game.py         # Lancement de l'interface graphique
├── algo/
│   ├── __init__.py
│   └── bfs_solver.py       # Algorithme BFS avec détection de deadlocks
├── controller/
│   ├── __init__.py
│   ├── game_controller.py  # Boucle de jeu, timer, reset, undo, auto-solve
│   ├── player_controller.py# Déplacements, poussée de caisses, historique
│   └── menu_controller.py  # Sélection de niveau, accès au classement
├── models/
│   ├── __init__.py         # Catalogue de niveaux (LEVELS)
│   ├── level_1.py          # Niveau facile (1 caisse)
│   ├── level_2.py          # Niveau moyen (2 caisses)
│   ├── level_3.py          # Niveau difficile (3 caisses)
│   └── score_manager.py    # Persistance SQLite des scores
├── view/
│   ├── __init__.py
│   └── build_level.py      # Rendu graphique Pygame
├── src/
│   └── textures/           # Images du jeu (player, box, point, grass)
└── data/
    └── scores.db           # Base de données SQLite (générée automatiquement)
```

## Solution algorithmique

### Représentation de la grille

La grille est représentée sous forme d'une **matrice aplatie** (liste 1D) :

| Valeur | Signification |
|--------|---------------|
| `0` | Case vide |
| `1` | Mur / obstacle |
| `2` | Caisse |
| `3` | Caisse sur un emplacement cible |
| `8` | Joueur |
| `9` | Emplacement cible |

### Algorithme BFS (Breadth-First Search)

Le solveur utilise une recherche en largeur pour explorer tous les états possibles du jeu :

1. **État** : un état est défini par `(position_joueur, positions_des_caisses)`
2. **Exploration** : le BFS explore chaque état niveau par niveau, garantissant de trouver la **solution optimale** (nombre minimum de coups)
3. **Optimisation – Détection de deadlocks** : les cases mortes (corners) sont pré-calculées pour élaguer les branches sans issue, réduisant considérablement l'espace de recherche

### Système de scoring

Les scores sont stockés dans une base de données **SQLite** locale :
- **Nombre de coups** : critère principal de classement
- **Temps de résolution** : critère secondaire (départage)
- Les scores sont enregistrés automatiquement à chaque victoire

## Méthodes principales

| Module | Méthode | Description |
|--------|---------|-------------|
| `algo.bfs_solver` | `bfs_solve(level)` | Résout un niveau par BFS, retourne la liste de directions |
| `algo.bfs_solver` | `apply_solution(level, solution)` | Applique une solution pour vérification |
| `controller.player_controller` | `move(dx, dy)` | Déplace le joueur et pousse les caisses |
| `controller.player_controller` | `undo()` | Annule le dernier mouvement |
| `controller.game_controller` | `reset()` | Réinitialise la partie |
| `controller.game_controller` | `main_loop()` | Lance la boucle de jeu Pygame |
| `controller.menu_controller` | `select_level(id)` | Sélectionne un niveau |
| `controller.menu_controller` | `get_level_leaderboard(id)` | Récupère le classement d'un niveau |
| `models.score_manager` | `save_score(...)` | Enregistre un score en BDD |
| `models.score_manager` | `get_leaderboard(...)` | Récupère le classement |
