"""
Gestionnaire de scores – Persistance SQLite.

Sauvegarde les scores des joueurs (nombre de coups, temps de résolution)
dans une base de données locale.
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'scores.db')


def _get_connection() -> sqlite3.Connection:
    """Ouvre (et crée si nécessaire) la base de données."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crée la table des scores si elle n'existe pas."""
    conn = _get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT    NOT NULL,
            level_id    INTEGER NOT NULL,
            moves       INTEGER NOT NULL,
            time_seconds REAL   NOT NULL,
            date        TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_score(player_name: str, level_id: int, moves: int, time_seconds: float):
    """Enregistre un nouveau score dans la base de données."""
    conn = _get_connection()
    conn.execute(
        """
        INSERT INTO scores (player_name, level_id, moves, time_seconds, date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (player_name, level_id, moves, round(time_seconds, 2),
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_leaderboard(level_id: int | None = None, limit: int = 10) -> list[dict]:
    """
    Récupère le classement trié par nombre de coups (puis par temps).
    Si level_id est fourni, filtre sur ce niveau.
    """
    conn = _get_connection()
    if level_id is not None:
        rows = conn.execute(
            """
            SELECT player_name, level_id, moves, time_seconds, date
            FROM scores
            WHERE level_id = ?
            ORDER BY moves ASC, time_seconds ASC
            LIMIT ?
            """,
            (level_id, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT player_name, level_id, moves, time_seconds, date
            FROM scores
            ORDER BY moves ASC, time_seconds ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_best_score(level_id: int) -> dict | None:
    """Retourne le meilleur score pour un niveau donné, ou None."""
    results = get_leaderboard(level_id=level_id, limit=1)
    return results[0] if results else None


# Initialiser la BDD au premier import
init_db()
