from .bfs_solver import bfs_solve, bfs_solve_sync, apply_solution
from .dfs_solver import dfs_solve, dfs_solve_sync
from .astar_solver import astar_solve, astar_solve_sync

# Catalogue des algorithmes disponibles
ALGORITHMS = {
    "MANUEL": {
        "name": "Jouer manuellement",
        "description": "Utilisez le clavier pour resoudre le niveau vous-meme",
        "solver": None,
        "solver_sync": None,
    },
    "BFS": {
        "name": "BFS (Breadth-First Search)",
        "description": "Recherche en largeur - Optimal garantit",
        "solver": bfs_solve,
        "solver_sync": bfs_solve_sync,
    },
    "DFS": {
        "name": "DFS (Depth-First Search)",
        "description": "Recherche en profondeur - Rapide mais non optimal",
        "solver": dfs_solve,
        "solver_sync": dfs_solve_sync,
    },
    "A*": {
        "name": "A* (A-Star)",
        "description": "Recherche informee - Optimal et plus rapide",
        "solver": astar_solve,
        "solver_sync": astar_solve_sync,
    },
}
