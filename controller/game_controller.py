import pygame
import time
from view import load_textures, draw_level
from controller.player_controller import PlayerController, EMPTY, WALL, BOX, BOX_ON_POINT, PLAYER, POINT
from controller.menu_controller import MenuController
from models.score_manager import save_score
from algo import ALGORITHMS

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

DIR_TO_DELTA = {
    "UP":    ( 0, -1),
    "DOWN":  ( 0,  1),
    "LEFT":  (-1,  0),
    "RIGHT": ( 1,  0),
}

AUTO_MOVE_DELAY = 150 # Plus rapide pour la demo de la solution

class GameController:
    def __init__(self, model=None, level_id: int = 1,
                 player_name: str = "Joueur", algo_key: str = "MANUEL"):
        self.menu = MenuController()
        self.player_name = player_name

        if model is not None:
            self.original_model = list(model)
            self.model = list(model)
            self.level_id = level_id
            self.menu.select_algorithm(algo_key)
        else:
            self.level_id = self.menu.get_selected_level_id()
            data = self.menu.get_selected_level_data()
            self.original_model = list(data)
            self.model = list(data)
            self.menu.select_algorithm("MANUEL")

        self.screen: pygame.Surface = None
        self.player = PlayerController(self.model)

        # Chronometre
        self.start_time: float = 0.0
        self.elapsed_time: float = 0.0

        # Auto-solve step-by-step logic
        self.auto_solution: list[str] = []
        self.auto_solving = False
        self.next_auto_move_time = 0

        # LIVE SOLVE GENERATOR
        self.live_solver_generator = None
        self.live_solver_state = None  # (pos, boxes) pour l'affichage en direct
        self.live_solver_visited = 0

    def reset(self):
        for i in range(len(self.model)):
            self.model[i] = self.original_model[i]
        self.player = PlayerController(self.model)
        self.auto_solving = False
        self.auto_solution = []
        self.live_solver_generator = None
        self.live_solver_state = None
        self.start_time = time.time()
        self.elapsed_time = 0.0

    def _load_level(self, level_id: int):
        data = self.menu.select_level(level_id)
        if data is None:
            return
        self.level_id = level_id
        self.original_model = list(data)
        self.model = list(data)
        self.player = PlayerController(self.model)
        self.auto_solving = False
        self.auto_solution = []
        self.live_solver_generator = None
        self.live_solver_state = None
        self.start_time = time.time()
        self.elapsed_time = 0.0

    # ══════════════════════════════════════════════════════════════════
    #  MENU PYGAME - 2 ETAPES (ALGO -> NIVEAU)
    # ══════════════════════════════════════════════════════════════════
    def _run_menu(self) -> bool:
        """
        Gere le menu en 2 etapes :
        Etape 0 : Choix de l'algorithme (ou Manuel)
        Etape 1 : Choix du niveau
        Retourne True pour lancer le jeu, False pour quitter.
        """
        clock = pygame.time.Clock()
        font_title = pygame.font.SysFont(None, 72)
        font_item  = pygame.font.SysFont(None, 34)
        font_small = pygame.font.SysFont(None, 26)

        algos = self.menu.get_available_algorithms()
        algo_keys = [a["key"] for a in algos]
        levels = self.menu.get_available_levels()

        sel_algo_idx = 0
        sel_level_idx = 0
        step = 0 # 0 = Choose Algo, 1 = Choose Level

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if step == 1:
                            step = 0 # Retour arriere
                        else:
                            return False

                    if event.key in (pygame.K_UP, pygame.K_w):
                        if step == 0:
                            sel_algo_idx = (sel_algo_idx - 1) % len(algos)
                        else:
                            sel_level_idx = (sel_level_idx - 1) % len(levels)

                    if event.key in (pygame.K_DOWN, pygame.K_s):
                        if step == 0:
                            sel_algo_idx = (sel_algo_idx + 1) % len(algos)
                        else:
                            sel_level_idx = (sel_level_idx + 1) % len(levels)

                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if step == 0:
                            # Valider l'algo, passer a l'etape 2
                            step = 1
                        else:
                            # Valider le niveau et lancer !
                            chosen_level = levels[sel_level_idx]["id"]
                            chosen_algo  = algo_keys[sel_algo_idx]
                            self._load_level(chosen_level)
                            self.menu.select_algorithm(chosen_algo)
                            return True

            self.screen.fill((25, 25, 35))
            w = self.screen.get_width()

            # ── TITLE
            title_text = "AUTO SOKOBAN"
            title = font_title.render(title_text, True, (100, 200, 255))
            self.screen.blit(title, title.get_rect(center=(w // 2, 60)))

            if step == 0:
                subtitle = font_small.render("1. Choisissez la methode de resolution", True, (160, 160, 160))
                self.screen.blit(subtitle, subtitle.get_rect(center=(w // 2, 120)))

                for i, algo in enumerate(algos):
                    y = 200 + i * 90
                    is_selected = (i == sel_algo_idx)

                    # HOVER BOX plus grand
                    if is_selected:
                        rect = pygame.Rect(w // 2 - 250, y - 20, 500, 80)
                        pygame.draw.rect(self.screen, (50, 80, 120), rect, border_radius=8)
                        pygame.draw.rect(self.screen, (100, 200, 255), rect, 2, border_radius=8)

                    color = (255, 255, 255) if is_selected else (160, 160, 160)
                    name_txt = font_item.render(algo["name"], True, color)
                    self.screen.blit(name_txt, name_txt.get_rect(center=(w // 2, y)))

                    desc_txt = font_small.render(algo["description"], True, (140, 140, 140))
                    self.screen.blit(desc_txt, desc_txt.get_rect(center=(w // 2, y + 30)))

                help_lines = ["[Fleches] Naviguer   [ENTREE] Suivant   [ECHAP] Quitter"]

            else:
                subtitle = font_small.render(f"Methode : {algos[sel_algo_idx]['name']}  |  2. Choisissez le niveau", True, (160, 160, 160))
                self.screen.blit(subtitle, subtitle.get_rect(center=(w // 2, 120)))

                for i, lvl in enumerate(levels):
                    y = 200 + i * 90
                    is_selected = (i == sel_level_idx)

                    if is_selected:
                        rect = pygame.Rect(w // 2 - 200, y - 20, 400, 80)
                        pygame.draw.rect(self.screen, (50, 80, 120), rect, border_radius=8)
                        pygame.draw.rect(self.screen, (100, 200, 255), rect, 2, border_radius=8)

                    color = (255, 255, 255) if is_selected else (160, 160, 160)
                    name_txt = font_item.render(lvl["name"], True, color)
                    self.screen.blit(name_txt, name_txt.get_rect(center=(w // 2, y)))

                    if lvl["best_moves"] is not None:
                        best_str = f"Record : {lvl['best_moves']} coups"
                        best_txt = font_small.render(best_str, True, (100, 220, 100))
                        self.screen.blit(best_txt, best_txt.get_rect(center=(w // 2, y + 30)))

                help_lines = ["[Fleches] Naviguer   [ENTREE] Jouer !   [ECHAP] Retour"]

            # ── Aide bas ──
            for i, line in enumerate(help_lines):
                txt = font_small.render(line, True, (100, 100, 100))
                self.screen.blit(txt, txt.get_rect(center=(w // 2, self.screen.get_height() - 40 + i * 25)))

            pygame.display.flip()
            clock.tick(60)


    def _build_render_model(self, state) -> list[int]:
        """Construit un modele plat pour draw_level a partir de l'etat tuple (pos, boxes)."""
        if state is None:
            return self.model

        pos, boxes = state
        res = [EMPTY] * len(self.original_model)

        for i, t in enumerate(self.original_model):
            if t == WALL:
                res[i] = WALL
            elif t == POINT or t == BOX_ON_POINT:
                res[i] = POINT

        for b in boxes:
            if res[b] == POINT:
                res[b] = BOX_ON_POINT
            else:
                res[b] = BOX

        res[pos] = PLAYER
        return res

    # ══════════════════════════════════════════════════════════════════
    #  BOUCLE PRINCIPALE DE JEU
    # ══════════════════════════════════════════════════════════════════
    def main_loop(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Sokoban Game")
        load_textures()

        if not self._run_menu():
            pygame.quit()
            return

        clock = pygame.time.Clock()
        self.start_time = time.time()

        won = False
        font      = pygame.font.SysFont(None, 80)
        font_info = pygame.font.SysFont(None, 36)
        font_small = pygame.font.SysFont(None, 28)

        # Lancer automatiquement si l'algo n'est pas manuel
        algo_key = self.menu.get_selected_algorithm_key()
        algo_name = ALGORITHMS[algo_key]["name"]
        solver = self.menu.get_selected_solver()

        if algo_key != "MANUEL" and solver is not None:
            self.live_solver_generator = solver(self.model, yield_every=500)
            self.live_solver_state = None

        while True:
            now = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if not self._run_menu():
                            pygame.quit()
                            return
                        algo_key = self.menu.get_selected_algorithm_key()
                        algo_name = ALGORITHMS[algo_key]["name"]
                        solver = self.menu.get_selected_solver()
                        self.reset()
                        won = False
                        if algo_key != "MANUEL" and solver is not None:
                            self.live_solver_generator = solver(self.model, yield_every=500)
                        continue

                    # Commandes si c'est le joueur en manuel (ou replay)
                    elif self.live_solver_generator is None and not self.auto_solving:
                        if not won:
                            if event.key == pygame.K_u:
                                self.player.undo()

                            elif event.key == pygame.K_r:
                                self.reset()

                            elif event.key in MOVE_KEYS:
                                dx, dy = MOVE_KEYS[event.key]
                                won = self.player.move(dx, dy)
                                if won:
                                    self._on_win()
                        else:
                            if event.key == pygame.K_r:
                                self.reset()
                                won = False

            # ── 1. LIVE SOLVE (Recherche de solution) ──
            if self.live_solver_generator is not None:
                # Extraire un fram de recherche pour le visualiser
                try:
                    step = next(self.live_solver_generator)
                    self.live_solver_visited = step["visited"]

                    if step["status"] == "exploring":
                        self.live_solver_state = step["state"]
                    elif step["status"] == "success":
                        print(f"Solution trouvee grace a {algo_key} en {len(step['path'])} coups !")
                        self.live_solver_state = None
                        self.live_solver_generator = None
                        self.auto_solution = step["path"]
                        self.auto_solving = True
                        self.next_auto_move_time = now + AUTO_MOVE_DELAY
                    elif step["status"] == "failed":
                        print("Aucune solution n'a pu etre trouvee.")
                        self.live_solver_state = None
                        self.live_solver_generator = None
                except StopIteration:
                    pass

            # ── 2. AUTO SOLVE (Animation de la solution trouvee) ──
            elif self.auto_solving and not won and now >= self.next_auto_move_time:
                if self.auto_solution:
                    direction = self.auto_solution.pop(0)
                    dx, dy = DIR_TO_DELTA[direction]
                    won = self.player.move(dx, dy)
                    self.next_auto_move_time = now + AUTO_MOVE_DELAY
                    if won:
                        self._on_win()
                else:
                    self.auto_solving = False

            # Temps ecoule uniquement en jeu manuel ou animation solution, on bloque le timer pendant la recherche live
            if not won and self.live_solver_generator is None:
                self.elapsed_time = time.time() - self.start_time
            elif self.live_solver_generator is not None:
                self.start_time = time.time()  # On degele au moment du demarrage de la solution

            # ── 3. RENDU DE LA GRILLE ──
            self.screen.fill((30, 30, 30))
            
            # Si on explore, on dessine l'etat en cours, sinon le modele reel interactif
            if self.live_solver_state is not None:
                render_model = self._build_render_model(self.live_solver_state)
                draw_level(self.screen, render_model)
            else:
                draw_level(self.screen, self.model)

            # HUD HAUT
            level_name = self.menu.levels[self.level_id]["name"]
            info_hud = font_small.render(
                f"{level_name}  |  Mode : {algo_name}", True, (160, 200, 255)
            )
            self.screen.blit(info_hud, (20, 20))

            # HUD BAS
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

            # INDICATEURS
            if self.live_solver_generator is not None:
                # Live exploration stats
                txt = font_info.render(f"Recherche en cours... Etats : {self.live_solver_visited}", True, (255, 100, 100))
                self.screen.blit(txt, (20, 50))
            elif self.auto_solving:
                remaining = len(self.auto_solution)
                auto_txt = font_info.render(
                    f"Lecture de la solution ({remaining} restants)", 
                    True, (100, 220, 255)
                )
                self.screen.blit(auto_txt, (20, 50))

            # Aide clavier
            help_lines = ["[ECHAP] Menu", "[R] Reset"]
            if algo_key == "MANUEL":
                help_lines.insert(0, "[U] Undo")
            for i, line in enumerate(help_lines):
                txt = font_small.render(line, True, (140, 140, 140))
                self.screen.blit(txt, (self.screen.get_width() - 200,
                                       self.screen.get_height() - 80 + i * 25))

            if won:
                overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 140))
                self.screen.blit(overlay, (0, 0))

                text = font.render("YOU WIN!", True, (255, 220, 0))
                rect = text.get_rect(center=(self.screen.get_width() // 2,
                                             self.screen.get_height() // 2 - 40))
                self.screen.blit(text, rect)

                if algo_key == "MANUEL":
                    score_txt = font_info.render(
                        f"{self.player.move_count} coups - {minutes:02d}:{seconds:02d}", True, (255, 255, 255)
                    )
                    score_rect = score_txt.get_rect(center=(self.screen.get_width() // 2,
                                                             self.screen.get_height() // 2 + 20))
                    self.screen.blit(score_txt, score_rect)

                restart_txt = font_small.render(
                    "[R] Recommencer   [ECHAP] Changer de niveau",
                    True, (180, 180, 180)
                )
                restart_rect = restart_txt.get_rect(center=(self.screen.get_width() // 2,
                                                             self.screen.get_height() // 2 + 60))
                self.screen.blit(restart_txt, restart_rect)

            pygame.display.flip()
            # Un frame rate tres eleve (ex 120) pour accelerer la visualisation du DFS/BFS
            clock.tick(120 if self.live_solver_generator else 60)

    # ── Score ────────────────────────────────────────────────────────
    def _on_win(self):
        self.elapsed_time = time.time() - self.start_time
        moves = self.player.move_count
        algo_key = self.menu.get_selected_algorithm_key()
        
        # On sauvegarde le score que si on joue manuellement !
        if algo_key == "MANUEL":
            print(f"[Victoire] Niveau {self.level_id} termine en "
                  f"{moves} coups, {self.elapsed_time:.1f}s")
            try:
                save_score(self.player_name, self.level_id, moves, self.elapsed_time)
                print("[Score] Sauvegarde en base de donnees.")
            except Exception as e:
                print(f"[Score] Erreur lors de la sauvegarde : {e}")
