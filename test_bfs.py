from models import LEVEL_1
from algo import bfs_solve

print("Résolution du niveau 1 en cours...")
solution = bfs_solve(LEVEL_1)

if solution:
    print(f"Solution en {len(solution)} coups :")
    print(" -> ".join(solution))
else:
    print("Pas de solution !")
