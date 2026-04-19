# Auto Sokoban

Jeu de Sokoban developpe en Python avec **Pygame**, integrant un mode de jeu manuel et un systeme de **resolution automatique** utilisant 3 algorithmes au choix : **BFS**, **DFS** et **A***.

## Contexte

Le Sokoban est un casse-tete ou le joueur doit pousser des caisses vers des emplacements cibles sur une grille. Ce projet implemente :
- Un moteur de jeu complet (deplacements, poussee de caisses, detection de victoire)
- Trois algorithmes de resolution : BFS (optimal), DFS (rapide), A* (optimal + rapide)
- Un menu de selection de niveau et d'algorithme
- Un systeme de classement persistant en base de donnees SQLite

## Prerequis

- **Python 3.10+**
- **Pygame** (`pip install pygame`)

## Installation

```bash
# Cloner le repository
git clone https://github.com/votre-utilisateur/auto-sokoban.git
cd auto-sokoban

# Verifier l'environnement et installer les dependances
python build-game.py
```

## Utilisation

### Lancer le jeu (interface graphique)

```bash
python display-game.py                 # Lance le menu de selection
python display-game.py --name Alice    # Jouer sous le pseudo "Alice"
```

### Via le script principal

```bash
python main.py                         # Lancer le jeu (menu)
python main.py --level 3               # Lancer le niveau 3 directement
python main.py --solve 1               # Resoudre le niveau 1 par BFS (console)
python main.py --scores                # Afficher le classement
python main.py --list-levels           # Lister les niveaux disponibles
```

### Controles en jeu

| Touche | Action |
|--------|--------|
| Fleches / WASD | Deplacer le personnage |
| `ESPACE` | Lancer / arreter la resolution automatique |
| `U` | Annuler le dernier coup (undo) |
| `R` | Reinitialiser la partie |
| `ECHAP` | Retour au menu |

### Menu de selection

| Touche | Action |
|--------|--------|
| `TAB` | Basculer entre la section Niveaux et Algorithmes |
| Fleches haut/bas | Naviguer dans la section active |
| `ENTREE` | Valider et lancer le jeu |
| `ECHAP` | Quitter |

## Architecture du projet

```
auto-sokoban/
|-- main.py                 # Point d'entree principal (CLI)
|-- build-game.py           # Construction et verification du projet
|-- display-game.py         # Lancement de l'interface graphique
|-- algo/
|   |-- __init__.py         # Catalogue des algorithmes (ALGORITHMS)
|   |-- bfs_solver.py       # Algorithme BFS (Breadth-First Search)
|   |-- dfs_solver.py       # Algorithme DFS (Depth-First Search)
|   |-- astar_solver.py     # Algorithme A* (A-Star)
|-- controller/
|   |-- __init__.py
|   |-- game_controller.py  # Boucle de jeu, menu Pygame, auto-solve
|   |-- player_controller.py# Deplacements, poussee de caisses, historique
|   |-- menu_controller.py  # Selection de niveau et d'algorithme
|-- models/
|   |-- __init__.py         # Catalogue de niveaux (LEVELS)
|   |-- level_1.py          # Niveau facile (1 caisse)
|   |-- level_2.py          # Niveau moyen (2 caisses)
|   |-- level_3.py          # Niveau difficile (3 caisses)
|   |-- score_manager.py    # Persistance SQLite des scores
|-- view/
|   |-- __init__.py
|   |-- build_level.py      # Rendu graphique Pygame
|-- src/
|   |-- textures/           # Images du jeu (player, box, point, grass)
|-- data/
    |-- scores.db           # Base de donnees SQLite (generee automatiquement)
```

## Solution algorithmique

### Representation de la grille

La grille est representee sous forme d'une **matrice aplatie** (liste 1D) :

| Valeur | Signification |
|--------|---------------|
| `0` | Case vide |
| `1` | Mur / obstacle |
| `2` | Caisse |
| `3` | Caisse sur un emplacement cible |
| `8` | Joueur |
| `9` | Emplacement cible |

### Algorithmes de resolution

#### BFS (Breadth-First Search)
- **Principe** : Exploration en largeur d'abord, niveau par niveau
- **Garantie** : Solution optimale (nombre minimum de coups)
- **Inconvenient** : Explore beaucoup d'etats, consomme de la memoire

#### DFS (Depth-First Search)
- **Principe** : Exploration en profondeur d'abord, avec limite de profondeur
- **Avantage** : Peut trouver une solution rapidement
- **Inconvenient** : Ne garantit PAS la solution optimale

#### A* (A-Star)
- **Principe** : Recherche informee avec heuristique f(n) = g(n) + h(n)
- **Heuristique** : Somme des distances de Manhattan (boites vers cibles)
- **Garantie** : Solution optimale, plus rapide que BFS grace au guidage

### Comparaison des performances

| Algorithme | Niveau 1 | Niveau 2 | Optimal ? |
|------------|----------|----------|-----------|
| BFS | 3 coups (14 etats) | 13 coups (4 860 etats) | Oui |
| DFS | 195 coups (2 548 etats) | 196 coups (14 519 etats) | Non |
| A* | 3 coups (14 etats) | 13 coups (1 684 etats) | Oui |

### Optimisation : Detection de deadlocks

Les trois algorithmes utilisent une detection de **cases mortes** (deadlocks) :
les cases non-cibles formant un coin avec des murs sont identifiees en pre-traitement.
Une boite poussee sur une case morte bloquerait irreversiblement le jeu,
ce qui permet d'elaguer ces branches et de reduire l'espace de recherche.

### Systeme de scoring

Les scores sont stockes dans une base de donnees **SQLite** locale :
- **Nombre de coups** : critere principal de classement
- **Temps de resolution** : critere secondaire (departage)
- Sauvegarde automatique a chaque victoire

## Methodes principales

| Module | Methode | Description |
|--------|---------|-------------|
| `algo.bfs_solver` | `bfs_solve(level)` | Resout par BFS |
| `algo.dfs_solver` | `dfs_solve(level)` | Resout par DFS |
| `algo.astar_solver` | `astar_solve(level)` | Resout par A* |
| `algo.bfs_solver` | `apply_solution(level, sol)` | Applique une solution pour verification |
| `controller.player_controller` | `move(dx, dy)` | Deplace le joueur et pousse les caisses |
| `controller.player_controller` | `undo()` | Annule le dernier mouvement |
| `controller.game_controller` | `reset()` | Reinitialise la partie |
| `controller.game_controller` | `main_loop()` | Lance le menu puis la boucle de jeu |
| `controller.menu_controller` | `select_level(id)` | Selectionne un niveau |
| `controller.menu_controller` | `select_algorithm(key)` | Selectionne un algorithme |
| `controller.menu_controller` | `get_selected_solver()` | Retourne la fonction de resolution |
| `models.score_manager` | `save_score(...)` | Enregistre un score en BDD |
| `models.score_manager` | `get_leaderboard(...)` | Recupere le classement |
