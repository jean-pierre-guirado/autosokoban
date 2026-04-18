import pygame
import time
from view import load_textures, draw_level
from controller.player_controller import PlayerController
from algo import bfs_solve
from models.score_manager import save_score, get_leaderboard

MOVE_KEYS = {
    pygame.K_UP:    ( 0, -1),
    pygame.K_DOWN:  ( 0,  1),
    pygame.K_LEFT:  (-1,  0),
    pygame.K_RIGHT: ( 1,  0),
    pygame.K_w:     ( 0, -1),
    pygame.K_s:     ( 0,  1),
    pygame.K_a:     (-1,  0),
    pygame.K_d:     ( 1,  0),
}

# Mapping direction names (from BFS) → (dx, dy)
DIR_TO_DELTA = {
    "UP":    ( 0, -1),
    "DOWN":  ( 0,  1),
    "LEFT":  (-1,  0),
    "RIGHT": ( 1,  0),
}

# Délai entre chaque coup de la solution auto (en ms)
AUTO_MOVE_DELAY = 300


class GameController:
    def __init__(self, model, level_id: int = 1, player_name: str = "Joueur"):
        self.original_model = list(model)    # copie de référence (pour reset)
        self.model = list(model)             # copie de travail
        self.level_id = level_id
        self.player_name = player_name
        self.screen: pygame.Surface = None
        self.player = PlayerController(self.model)

        # ── Chronomètre ──
        self.start_time: float = 0.0
        self.elapsed_time: float = 0.0

        # ── État du mode auto-solve ──
        self.auto_solution: list[str] = []
        self.auto_solving = False
        self.next_auto_move_time = 0

    # ── Reset : réinitialiser la partie ───────────────────────────────
    def reset(self):
        """Réinitialise la grille à son état initial."""
        for i in range(len(self.model)):
            self.model[i] = self.original_model[i]
        self.player = PlayerController(self.model)
        self.auto_solving = False
        self.auto_solution = []
        self.start_time = time.time()
        self.elapsed_time = 0.0

    # ── Boucle principale ────────────────────────────────────────────
    def main_loop(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("Sokoban Game")
        load_textures()
        clock = pygame.time.Clock()

        self.start_time = time.time()

        won = False
        font      = pygame.font.SysFont(None, 80)
        font_info = pygame.font.SysFont(None, 36)
        font_small = pygame.font.SysFont(None, 28)

        while True:
            now = pygame.time.get_ticks()

            # ── Événements ──
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if event.type == pygame.KEYDOWN:
                    # ÉCHAP → quitter le jeu
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return

                    if not won:
                        # ESPACE → lancer / arrêter l'auto-solve
                        if event.key == pygame.K_SPACE:
                            if self.auto_solving:
                                self.auto_solving = False
                                self.auto_solution = []
                            else:
                                self._start_auto_solve(now)

                        # U → Undo (annuler le dernier coup)
                        elif event.key == pygame.K_u:
                            self.auto_solving = False
                            self.auto_solution = []
                            self.player.undo()

                        # R → Reset (réinitialiser la partie)
                        elif event.key == pygame.K_r:
                            self.reset()
                            won = False

                        # Mouvement manuel (désactive l'auto-solve)
                        elif event.key in MOVE_KEYS:
                            self.auto_solving = False
                            self.auto_solution = []
                            dx, dy = MOVE_KEYS[event.key]
                            won = self.player.move(dx, dy)
                            if won:
                                self._on_win()

                    else:
                        # En mode victoire : R pour reset
                        if event.key == pygame.K_r:
                            self.reset()
                            won = False

            # ── Auto-solve : jouer le prochain coup ──
            if self.auto_solving and not won and now >= self.next_auto_move_time:
                if self.auto_solution:
                    direction = self.auto_solution.pop(0)
                    dx, dy = DIR_TO_DELTA[direction]
                    won = self.player.move(dx, dy)
                    self.next_auto_move_time = now + AUTO_MOVE_DELAY
                    if won:
                        self._on_win()
                else:
                    self.auto_solving = False

            # ── Calcul du temps écoulé ──
            if not won:
                self.elapsed_time = time.time() - self.start_time

            # ── Rendu ──
            self.screen.fill((30, 30, 30))
            draw_level(self.screen, self.model)

            # HUD : Compteur de coups et temps
            moves_text = font_info.render(
                f"Coups : {self.player.move_count}", True, (220, 220, 220)
            )
            self.screen.blit(moves_text, (20, self.screen.get_height() - 80))

            minutes = int(self.elapsed_time) // 60
            seconds = int(self.elapsed_time) % 60
            time_text = font_info.render(
                f"Temps : {minutes:02d}:{seconds:02d}", True, (220, 220, 220)
            )
            self.screen.blit(time_text, (20, self.screen.get_height() - 45))

            # Indicateur « auto-solve en cours »
            if self.auto_solving:
                remaining = len(self.auto_solution)
                info_text = font_info.render(
                    f"Auto-solve en cours… ({remaining} coups restants)",
                    True, (100, 220, 255)
                )
                self.screen.blit(info_text, (20, 20))

            # Aide clavier en bas à droite
            help_lines = ["[U] Undo", "[R] Reset", "[ESPACE] Auto-solve", "[ÉCHAP] Quitter"]
            for i, line in enumerate(help_lines):
                txt = font_small.render(line, True, (140, 140, 140))
                self.screen.blit(txt, (self.screen.get_width() - 200,
                                       self.screen.get_height() - 110 + i * 25))

            if won:
                # Overlay semi-transparent
                overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 140))
                self.screen.blit(overlay, (0, 0))

                text = font.render("YOU WIN!", True, (255, 220, 0))
                rect = text.get_rect(center=(self.screen.get_width() // 2,
                                             self.screen.get_height() // 2 - 40))
                self.screen.blit(text, rect)

                score_txt = font_info.render(
                    f"{self.player.move_count} coups – {minutes:02d}:{seconds:02d}",
                    True, (255, 255, 255)
                )
                score_rect = score_txt.get_rect(center=(self.screen.get_width() // 2,
                                                         self.screen.get_height() // 2 + 20))
                self.screen.blit(score_txt, score_rect)

                restart_txt = font_small.render(
                    "Appuyez sur [R] pour recommencer ou [ÉCHAP] pour quitter",
                    True, (180, 180, 180)
                )
                restart_rect = restart_txt.get_rect(center=(self.screen.get_width() // 2,
                                                             self.screen.get_height() // 2 + 60))
                self.screen.blit(restart_txt, restart_rect)

            pygame.display.flip()
            clock.tick(60)

    # ── Lancement du BFS ─────────────────────────────────────────────
    def _start_auto_solve(self, now: int):
        """Lance le solveur BFS sur l'état actuel du niveau."""
        solution = bfs_solve(self.model)

        if solution:
            self.auto_solution = solution
            self.auto_solving = True
            self.next_auto_move_time = now + AUTO_MOVE_DELAY
            print(f"[Auto-solve] Solution de {len(solution)} coups trouvée.")
        else:
            print("[Auto-solve] Aucune solution trouvée pour l'état actuel.")

    # ── Sauvegarde du score à la victoire ────────────────────────────
    def _on_win(self):
        """Appelé quand le joueur gagne : sauvegarde le score en BDD."""
        self.elapsed_time = time.time() - self.start_time
        moves = self.player.move_count
        print(f"[Victoire] Niveau {self.level_id} terminé en "
              f"{moves} coups, {self.elapsed_time:.1f}s")
        try:
            save_score(self.player_name, self.level_id, moves, self.elapsed_time)
            print("[Score] Sauvegardé en base de données.")
        except Exception as e:
            print(f"[Score] Erreur lors de la sauvegarde : {e}")
