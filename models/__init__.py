"""
Module models – Données des niveaux et catalogue.
"""
from .level_1 import LEVEL_1
from .level_2 import LEVEL_2
from .level_3 import LEVEL_3

# Catalogue de niveaux indexé par numéro
LEVELS = {
    1: {"name": "Niveau 1 – Facile",    "data": LEVEL_1},
    2: {"name": "Niveau 2 – Moyen",     "data": LEVEL_2},
    3: {"name": "Niveau 3 – Difficile", "data": LEVEL_3},
}