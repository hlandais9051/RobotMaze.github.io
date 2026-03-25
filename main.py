# Importation des modules nécessaires
import random, time
from turtle import tracer
from PySide6.QtWidgets import QApplication
from robot_turtle import create_turtle_interface, load_data, create_turtles, save_data, turtle
from mainGUI import MainWidget

# Constantes du jeu
holes = 4  # Nombre de trous sur le plateau
walls = 10  # Nombre de murs sur le plateau
ices = 15   # Nombre de cases de glace sur le plateau

class Game:
    """
    Classe principale du jeu TurtleTankFighter qui gère toute la logique du jeu.

    Cette classe s'occupe de :
    - L'initialisation du plateau de jeu
    - La gestion des déplacements des robots
    - La gestion des cartes et des tours
    - Les collisions et les combats
    - L'affichage graphique.
    """

    def __init__(self, json_file: str, selected_cards):
        """
        Initialise une nouvelle partie du jeu.

        Args:
            json_file (str): Chemin vers le fichier JSON contenant la configuration initiale
            selected_cards (int): Nombre de cartes que chaque joueur peut sélectionner par tour
        """
        # Chargement des données initiales du jeu (plateau, joueurs, murs, glaces, trous)
        self.game = load_data(json_file)
        self.selected_cards = selected_cards

        # Initialisation de l'interface graphique Qt pour la sélection des cartes
        self.app = QApplication([])
        self.win = MainWidget("TurtleTankFighter", self.selected_cards)

        # Tableau pour suivre les changements de dégâts de chaque joueur
        self.last_damages = [None] * len(self.game["players"])

        # Configuration du turtle qui affichera les statuts des joueurs
        self.status_writer = turtle.Turtle()
        self.status_writer.hideturtle()  # Cache la flèche du turtle
        self.status_writer.penup()       # Évite de tracer lors des déplacements
        self.status_writer.goto(-300, 200)  # Position initiale pour l'affichage des statuts
        self.status_writer.color("black")

        # Calcul de la position centrale pour le drapeau
        self.flag_pos = [len(self.game["board"]) // 2, len(self.game["board"][0]) // 2]

        # Initialisation de l'interface graphique du jeu avec l'image de fond
        create_turtle_interface(bgpic=f"./assets/{self.game['bgpic']}")
        self.place_items(holes, walls, ices)

        # Désactive l'animation pendant la création des éléments
        tracer(False)
        self.create_walls()    # Création des murs
        self.create_holes()    # Création des trous
        self.create_ice()      # Création des cases de glace
        self.create_flag()     # Création du drapeau
        tracer(True)          # Réactive l'animation

        # Création des tortues robots pour chaque joueur
        self.robot_turtles = create_turtles(self.game)
        self.victory = None  # État de victoire (None = pas de gagnant)

    def place_items(self, nb_holes, nb_walls, nb_ice):
        """
        Place aléatoirement les obstacles sur le plateau de jeu.

        Args:
            nb_holes (int) : Nombre de trous à placer
            nb_walls (int) : Nombre de murs à placer
            nb_ice (int) : Nombre de cases de glace à placer
        """
        player_pos = [self.flag_pos, ] + [[x[1]["x"], x[1]["y"]] for x in self.game['players']]

        # Placement aléatoire des trous
        for _ in range(nb_holes):
            satisfied = False
            while not satisfied:
                # Génère des coordonnées aléatoires en évitant les bords
                x = random.randint(2, len(self.game["board"]) - 3)
                y = random.randint(2, len(self.game["board"]) - 3)
                # Vérifie qu'il n'y a pas déjà un objet ou un joueur à cet endroit
                if self.game["board"][x][y] not in ["h", "w", "i"] and [x, y] not in player_pos:
                    satisfied = True
                    self.game["board"][x][y] = "h"

        # Placement aléatoire des murs avec moins de restrictions sur les bords
        for _ in range(nb_walls):
            satisfied = False
            while not satisfied:
                x = random.randint(1, len(self.game["board"]) - 2)
                y = random.randint(1, len(self.game["board"]) - 2)
                if self.game["board"][x][y] not in ["w", "h", "i"] and [x, y] not in player_pos:
                    satisfied = True
                    self.game["board"][x][y] = "w"

        # Placement aléatoire des cases de glace
        for _ in range(nb_ice):
            satisfied = False
            while not satisfied:
                x = random.randint(2, len(self.game["board"]) - 3)
                y = random.randint(2, len(self.game["board"]) - 3)
                if self.game["board"][x][y] not in ["i", "w", "h"] and [x, y] not in player_pos:
                    satisfied = True
                    self.game["board"][x][y] = "i"

    def create_walls(self):
        """Crée l'affichage graphique des murs sur le plateau."""
        for x in range(len(self.game["board"])):
            for y in range(len(self.game["board"][0])):
                if self.game["board"][x][y] == "w":
                    wall = turtle.Turtle()
                    wall.penup()
                    wall.hideturtle()
                    wall.shape("square")
                    wall.color("grey")
                    wall.shapesize(stretch_wid=1.5, stretch_len=1.5)
                    wall.goto(self.grid_to_screen(x, y))
                    wall.showturtle()

    def create_holes(self):
        """Crée l'affichage graphique des trous sur le plateau."""
        for x in range(len(self.game["board"])):
            for y in range(len(self.game["board"][0])):
                if self.game["board"][x][y] == "h":
                    hole = turtle.Turtle()
                    hole.penup()
                    hole.hideturtle()
                    hole.shape("square")
                    hole.color("black")
                    hole.shapesize(stretch_wid=1.5, stretch_len=1.5)
                    hole.goto(self.grid_to_screen(x, y))
                    hole.showturtle()

    def create_ice(self):
        """Crée l'affichage graphique des cases de glace sur le plateau."""
        for x in range(len(self.game["board"])):
            for y in range(len(self.game["board"][0])):
                if self.game["board"][x][y] == "i":
                    ice = turtle.Turtle()
                    ice.penup()
                    ice.hideturtle()
                    ice.shape("square")
                    ice.color("cyan")
                    ice.shapesize(stretch_wid=1.5, stretch_len=1.5)
                    ice.goto(self.grid_to_screen(x, y))
                    ice.showturtle()

    def create_flag(self):
        """Crée l'affichage graphique du drapeau au centre du plateau."""
        x, y = self.flag_pos
        flag = turtle.Turtle()
        flag.penup()
        flag.hideturtle()
        flag.shape("triangle")
        flag.color("blue")
        flag.shapesize(stretch_wid=1, stretch_len=1)
        flag.goto(self.grid_to_screen(x, y))
        flag.showturtle()

    def is_occupied(self, x, y):
        """
        Vérifie si une case est occupée par un robot.

        Args:
            x (int) : Coordonnée X de la case
            y (int) : Coordonnée Y de la case

        Returns:
            int or None: Index du robot occupant la case ou None si la case est libre
        """
        for tank in range(len(self.game["players"])):
            if self.game["players"][tank][1]["alive"]:
                pos = self.game["players"][tank][1]
                if pos["x"] == x and pos["y"] == y:
                    return tank  # retourne l’index du tank occupant
        return None

    def check_victory(self):
        """
        Vérifie si un joueur a gagné en atteignant le drapeau.

        Returns:
            str or None: Message de victoire si un joueur a gagné, None sinon
        """
        x, y = self.flag_pos
        n = 0
        for tank in range(len(self.game["players"])):
            if self.game["players"][tank][1]["alive"]:
                n += 1
                pos = self.game["players"][tank][1]
                if pos["x"] == x and pos["y"] == y:
                    self.victory = (tank, f"{self.game["players"][tank][1]["color"]} ")
                    return f"le robot {self.game["players"][tank][1]["color"]} a gagné la partie"
        return None

    def forward(self, player, value):
        """
        Déplace un robot vers l'avant ou l'arrière.

        Args:
            player (int) : Index du joueur à déplacer
            value (int) : Nombre de cases de déplacement (positif pour avant, négatif pour arrière)
        """
        # Correspondance entre les directions (0-3) et les déplacements en (x, y)
        # 0 = est, 1 = nord, 2 = ouest, 3 = sud
        directions = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}

        direction = self.game["players"][player][1]["direction"]
        dx, dy = directions[direction]  # Obtient le vecteur de déplacement selon la direction
        x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]

        # Déplace le robot case par case selon la valeur demandée
        for _ in range(abs(value)):
            step = 1 if value > 0 else -1  # Détermine si on avance ou recule
            new_x, new_y = x + dx * step, y + dy * step
            # Essaie de pousser les robots qui bloquent le chemin
            if self.try_push_chain(new_x, new_y, dx * step, dy * step):
                x, y = new_x, new_y
            else:
                break  # Arrête le mouvement si on ne peut plus avancer

        # Met à jour la position du robot et actualise son affichage
        self.game["players"][player][1]["x"] = x
        self.game["players"][player][1]["y"] = y
        self.robot_turtles[player].move(self.game["players"][player][1])

        # Vérifie si le robot est tombé dans un trou
        self.check_for_hole(player)
        # Vérifie si le robot a atteint le drapeau
        self.check_victory()

    def try_push_chain(self, x, y, dx, dy):
        """
        Tente de pousser une chaîne de robots dans une direction donnée.

        Args:
            x (int): Coordonnée X de départ
            y (int): Coordonnée Y de départ
            dx (int): Déplacement en X (-1, 0, 1)
            dy (int): Déplacement en Y (-1, 0, 1)

        Returns:
            bool: True si le déplacement est possible, False sinon
        """
        if not (0 <= x < len(self.game["board"]) and 0 <= y < len(self.game["board"][0])):
            return False
        if self.game["board"][x][y] == "w":
            return False
        occupant = self.is_occupied(x, y)
        if occupant is None:
            return True
        next_x, next_y = x + dx, y + dy
        if not self.try_push_chain(next_x, next_y, dx, dy):
            return False
        self.game["players"][occupant][1]["x"] = next_x
        self.game["players"][occupant][1]["y"] = next_y
        self.robot_turtles[occupant].move(self.game["players"][occupant][1])
        self.check_for_hole(occupant)
        if not self.game["players"][occupant][1]["alive"]:
            return True
        while self.game["board"][next_x][next_y] == "i":
            future_x, future_y = next_x + dx, next_y + dy
            if not (0 <= future_x < len(self.game["board"]) and 0 <= future_y < len(self.game["board"][0])):
                break
            if self.game["board"][future_x][future_y] == "w":
                break
            if self.is_occupied(future_x, future_y) is not None:
                break
            self.game["players"][occupant][1]["x"] = future_x
            self.game["players"][occupant][1]["y"] = future_y
            self.robot_turtles[occupant].move(self.game["players"][occupant][1])
            self.check_for_hole(occupant)
            if not self.game["players"][occupant][1]["alive"]:
                break
            self.check_victory()
            if self.victory:
                break
            next_x, next_y = future_x, future_y
        self.check_victory()
        return True

    def choose_card(self):
        """
        Distribue aléatoirement des cartes aux joueurs au début de chaque tour.
        Mélange le deck et donne cinq cartes à chaque joueur.
        """
        self.game["original_deck"] = self.game["deck"][:]
        random.shuffle(self.game["original_deck"])
        for player in range(len(self.game["players"])):
            self.game['players'][player][0] = []
            for _ in range(5):
                self.game['players'][player][0].append(self.game["original_deck"].pop())

    def print_deck(self):
        """
        Affiche les cartes choisies par chaque joueur.
        Pour les robots IA, sélectionne aléatoirement parmi leurs cartes.
        """
        for player in range(1, len(self.game["players"])):
            cards = self.game["players"][player][0]
            chosen_cards = random.sample(cards, self.selected_cards)
            self.game["players"][player][0] = chosen_cards

    def power_card(self):
        """
        Détermine l'ordre de jeu des robots en fonction de la puissance des cartes jouées.
        Les cartes les plus puissantes sont jouées en premier.
        """
        self.turn_orders = []  #  liste de l'ordre des joueurs pour chaque tour
        for action in range(len(self.game["players"][0][0])):
            power_list = []
            for player in range(len(self.game["players"])):
                card = self.game['players'][player][0][action]
                power_list.append((player, card[1]))  # (joueur, puissance)
            power_list.sort(key=lambda x: x[1], reverse=True)
            self.turn_orders.append([p[0] for p in power_list])  # on garde seulement les joueurs dans l'ordre

    def card_choice(self, player_cards):
        """
        Enregistre les cartes choisies par le joueur humain.

        Args:
            player_cards (list) : Liste des cartes choisies par le joueur
        """
        self.game["players"][0][0] = player_cards

    def check_for_hole(self, player):
        """
        Vérifie si un robot est tombé dans un trou et le désactive si c'est le cas.

        Args:
            player (int) : Index du joueur à vérifier
        """
        # Vérifie si un joueur tombe dans un trou
        if not self.game["players"][player][1]["alive"]:
            return
        x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]
        if self.game["board"][x][y] == "h":
            self.game["players"][player][1]["alive"] = False  # Le joueur est désactivé.
            robot_turtle = self.robot_turtles[player].turtle
            size = 1.0
            while size >= 0.1:
                robot_turtle.shapesize(stretch_wid=size, stretch_len=size)
                time.sleep(0.05)
                size -= 0.1
            robot_turtle.hideturtle()

    def play_card(self):
        """
        Exécute les actions des cartes jouées par chaque robot dans l'ordre déterminé.
        Gère les mouvements, rotations et effets spéciaux des cartes.
        """
        # Pour chaque action dans la séquence de cartes
        for action in range(len(self.game["players"][0][0])):
            if self.victory:
                break  # Arrête le jeu si un joueur a gagné

            # Récupère les cartes des joueurs encore en vie pour cette action
            alive_cards = [(self.game["players"][p][1]["color"], self.game["players"][p][0][0][0])
                           for p in self.turn_orders[action]
                           if self.game["players"][p][1]["alive"] and self.game["players"][p][0]]

            # Vérifie s'il reste des joueurs en vie
            if len(alive_cards) == 0:
                break

            order = self.turn_orders[action]
            for player in order:
                if self.victory:
                    break

                # Vérifie si le joueur a des cartes et est en vie
                if not self.game['players'][player][0]:  # s'il n'a plus de cartes
                    pass
                self.check_for_hole(player)
                if self.game['players'][player][1]["alive"]:
                    if self.game['players'][player][0]:
                        # Récupère et applique l'effet de la carte
                        card = self.game['players'][player][0].pop(0)[0]
                        direction = self.game['players'][player][1]['direction']

                        # Gestion des différents types de cartes
                        if card == "U":  # Demi-tour (180°)
                            self.game['players'][player][1]['direction'] = (direction + 2) % 4
                            self.robot_turtles[player].move(self.game["players"][player][1])
                        elif card == "L":  # Rotation gauche (90°)
                            self.game['players'][player][1]['direction'] = (direction + 1) % 4
                            self.robot_turtles[player].move(self.game["players"][player][1])
                        elif card == "R":  # Rotation droite (-90°)
                            self.game['players'][player][1]['direction'] = (direction - 1) % 4
                            self.robot_turtles[player].move(self.game["players"][player][1])
                        elif card == "B":  # Marche arrière avec gestion de la glace
                            self.forward(player, -1)
                            x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]
                            while self.game["board"][x][y] == "i":  # Continue de glisser sur la glace
                                prev_x, prev_y = x, y
                                self.forward(player, -1)
                                x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]
                                if (x, y) == (prev_x, prev_y):  # Empêche les boucles infinies
                                    break
                        elif card in ["F1", "F2", "F3"]:  # Marche avant de 1 à 3 cases
                            for _ in range(int(card[-1])):  # Nombre de cases à avancer
                                if not self.victory and self.game['players'][player][1]["alive"]:
                                    self.forward(player, 1)
                                    self.check_for_hole(player)
                                    x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]
                                    while self.game["board"][x][y] == "i":  # Gestion de la glace
                                        prev_x, prev_y = x, y
                                        self.forward(player, 1)
                                        self.check_for_hole(player)
                                        x, y = self.game["players"][player][1]["x"], self.game["players"][player][1]["y"]
                                        if (x, y) == (prev_x, prev_y):  # Évite les boucles infinies
                                            break
                        elif card == "ROCKET":
                            # Configuration de la direction du tir en fonction de l'orientation du robot
                            directions = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
                            screen = turtle.getscreen()
                            turtle.hideturtle()
                            screen.tracer(0)  # Désactive l'animation pour une meilleure performance

                            # Récupère les informations du robot qui tire
                            robot = self.game["players"][player][1]
                            x, y = robot["x"], robot["y"]  # Position actuelle du robot
                            direction = robot["direction"]  # Direction dans laquelle le robot regarde
                            dx, dy = directions[direction]  # Vecteur de déplacement de la roquette
                            tx, ty = x + dx, y + dy  # Position suivante de la roquette

                            # Création de l'objet graphique représentant la roquette
                            rocket = turtle.Turtle()
                            rocket.shape("circle")
                            rocket.shapesize(1)  # Taille de la roquette
                            rocket.color("black")
                            rocket.penup()
                            rocket.hideturtle()
                            rocket.goto(self.grid_to_screen(x, y))  # Place la roquette à la position du robot
                            rocket.showturtle()

                            active = True  # Contrôle si la roquette continue son trajet
                            while active:
                                # Vérifie si la roquette sort du plateau
                                if not (0 <= tx < len(self.game["board"]) and 0 <= ty < len(self.game["board"][0])):
                                    rocket.hideturtle()  # Cache la roquette si elle sort du plateau
                                    break

                                # Vérifie si la roquette touche un mur
                                if self.game["board"][tx][ty] == "w":
                                    rocket.hideturtle()  # Cache la roquette si elle touche un mur
                                    break

                                # Vérifie si la roquette touche un autre robot
                                for idx, (_, other_robot) in enumerate(self.game["players"]):
                                    if idx != player and other_robot["alive"] and other_robot["x"] == tx and other_robot["y"] == ty:
                                        other_robot["alive"] = False  # Désactive le robot touché
                                        self.explode_robot(other_robot)  # Crée l'animation d'explosion
                                        active = False  # Arrête le déplacement de la roquette
                                        rocket.hideturtle()
                                        break

                                # Continue le déplacement de la roquette si elle n'a rien touché
                                if active:
                                    screen_x, screen_y = self.grid_to_screen(tx, ty)  # Convertit les coordonnées
                                    rocket.goto(screen_x, screen_y)  # Déplace la roquette
                                    tx += dx  # Calcule la prochaine position
                                    ty += dy
                                    screen.update()  # Met à jour l'affichage
                                    time.sleep(0.05)  # Délai pour l'animation

                            screen.tracer(1)  # Réactive l'animation
                    check = self.check_victory()
                    if check:
                        break
                time.sleep(0)

    def grid_to_screen(self, cx, cy):
        """
        Convertit les coordonnées de la grille en coordonnées d'écran.

        Args:
            cx (int) : Coordonnée X dans la grille
            cy (int) : Coordonnée Y dans la grille
        """
        return (cx - 6.52) * 32, (cy - 6.47) * 32

    def shoot_robots(self):
        """
        Gère la phase de tir des robots.
        Chaque robot tire un laser dans la direction où il fait face.
        Les lasers peuvent endommager d'autres robots.
        """
        # Configuration des directions pour les tirs de laser
        directions = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
        screen = turtle.getscreen()
        turtle.hideturtle()
        screen.tracer(0)  # Désactive l'animation pour une meilleure performance

        # Liste pour stocker tous les tirs en cours
        shots = []

        # Création des tirs pour chaque robot vivant
        for player_idx, (_, robot) in enumerate(self.game["players"]):
            if robot["alive"] and not self.victory:
                # Position initiale du tir (position du robot)
                x, y = robot["x"], robot["y"]
                direction = robot["direction"]
                dx, dy = directions[direction]
                tx, ty = x + dx, y + dy  # Position suivante du tir

                # Création de l'objet turtle pour représenter le laser
                laser = turtle.Turtle()
                laser.shape("circle")
                laser.shapesize(0.5)  # Petite taille pour représenter le laser
                laser.color("red")
                laser.penup()
                laser.hideturtle()
                laser.goto(self.grid_to_screen(x, y))
                laser.showturtle()

                # Ajoute le tir à la liste avec ses propriétés
                shots.append({
                    "shoot": laser,       # L'objet turtle du laser
                    "x": tx,             # Position X actuelle
                    "y": ty,             # Position Y actuelle
                    "dx": dx,            # Direction X du tir
                    "dy": dy,            # Direction Y du tir
                    "active": True,      # État du tir
                    "player": player_idx # Joueur qui a tiré
                })

        screen.update()
        screen.tracer(1)  # Réactive l'animation

        # Boucle tant qu'il y a des tirs actifs
        while any(shot["active"] for shot in shots):
            for shot in shots:
                if not shot["active"]:
                    continue

                tx, ty = shot["x"], shot["y"]

                # Vérifie si le tir sort du plateau
                if not (0 <= tx < len(self.game["board"]) and 0 <= ty < len(self.game["board"][0])):
                    shot["active"] = False
                    shot["shoot"].hideturtle()
                    continue

                # Vérifie si le tir touche un mur
                if self.game["board"][tx][ty] == "w":
                    shot["active"] = False
                    shot["shoot"].hideturtle()
                    continue

                # Vérifie si le tir touche un autre robot
                for idx, (_, robot) in enumerate(self.game["players"]):
                    if idx != shot["player"] and robot["alive"] and robot["x"] == tx and robot["y"] == ty:
                        robot["damages"] += 1  # Augmente les dégâts du robot touché
                        # Désactive le robot s'il a trop de dégâts
                        if robot["damages"] >= 5:
                            robot["alive"] = False
                            self.explode_robot(robot)
                        shot["active"] = False
                        shot["shoot"].hideturtle()
                        # Met à jour l'affichage des dégâts si nécessaire
                        if self.last_damages[idx] != robot["damages"]:
                            self.last_damages[idx] = robot["damages"]
                        break

                # Déplace le tir s'il est toujours actif
                if shot["active"]:
                    screen_x, screen_y = self.grid_to_screen(tx, ty)
                    shot["shoot"].goto(screen_x, screen_y)
                    shot["x"] += shot["dx"]
                    shot["y"] += shot["dy"]

            screen.update()
            time.sleep(0.005)  # Petit délai pour l'animation

        # Met à jour l'affichage des dégâts à la fin des tirs
        self.update_damage_display()

    def explode_robot(self, robot):
        """
        Crée une animation d'explosion lorsqu'un robot est détruit.

        Args:
            robot (dict) : Dictionnaire contenant les informations du robot détruit
        """
        # Configuration de l'écran et création de la tortue d'explosion
        screen = turtle.getscreen()
        explosion = turtle.Turtle()
        explosion.shape("circle")  # Forme circulaire pour l'explosion
        explosion.hideturtle()
        explosion.penup()
        explosion.color("orange", "red")  # Couleurs de l'explosion

        # Recherche de l'index du robot détruit
        robot_index = None
        for idx, (_, r) in enumerate(self.game["players"]):
            if r == robot:
                robot_index = idx
                break

        # Animation de l'explosion si le robot est trouvé
        if robot_index is not None:
            robot_turtle = self.robot_turtles[robot_index].turtle
            x, y = robot_turtle.position()  # Position du robot
            explosion.goto(x, y)  # Place l'explosion sur le robot
            explosion.showturtle()

            # Animation de l'explosion qui grandit
            for size in range(1, 20, 2):
                explosion.shapesize(stretch_wid=size * 0.1, stretch_len=size * 0.1)
                screen.update()
                time.sleep(0.05)  # Délai pour voir l'animation

            # Nettoyage après l'explosion
            robot_turtle.hideturtle()  # Cache le robot détruit
            explosion.hideturtle()
            explosion.clear()
            explosion.reset()
            explosion.hideturtle()

    def update_damage_display(self):
        """
        Met à jour l'affichage des points de dégâts de chaque robot.
        Affiche 'HS' pour les robots détruits.
        """
        # Efface l'ancien affichage et réinitialise la position
        self.status_writer.clear()
        self.status_writer.goto(-800, 200)  # Position initiale de l'affichage

        # Affiche les dégâts pour chaque robot
        for idx, (player_name, robot) in enumerate(self.game["players"]):
            if robot["alive"]:
                status = f"{robot['color']}: {robot['damages']} dégâts"  # Robot vivant
            else:
                status = f"{robot['color']}: HS"  # Robot détruit (Hors Service)
            # Écrit le statut avec une police lisible
            self.status_writer.write(status, align="left", font=("Arial", 20, "normal"))
            self.status_writer.sety(self.status_writer.ycor() - 40)  # Espace entre chaque ligne

    def start_game(self):
        """
        Lance et gère la boucle principale du jeu.
        Coordonne les différentes phases de jeu jusqu'à la victoire ou l'élimination de tous les joueurs.

        Returns:
            bool: True si les joueurs veulent rejouer, False sinon
        """
        # Boucle principale : continue tant qu'il n'y a pas de victoire et qu'au moins un joueur est vivant
        while not self.victory and any(p[1]["alive"] for p in self.game["players"]):
            self.choose_card()  # Distribution des cartes

            # Gestion du tour du joueur humain s'il est vivant
            if self.game["players"][0][1]["alive"]:
                self.win.show_cards(self.game["players"][0][0])  # Affiche l'interface de sélection
                self.app.exec()  # Attend la sélection du joueur
                self.game["players"][0][0] = self.win.validate_order()  # Récupère l'ordre des cartes

            # Exécution du tour
            self.print_deck()  # Affiche les cartes choisies
            self.power_card()  # Détermine l'ordre de jeu
            self.play_card()   # Exécute les actions des cartes
            self.shoot_robots()  # Phase de tir

        # Gestion de l'affichage de fin de partie
        self.win.victory(self.victory if any(p[1]["alive"] for p in self.game["players"]) else (None, "Personne n'"))  # Affiche le message
        # Finalisation de la partie
        self.app.exec()  # Attend que le joueur ferme la fenêtre de victoire
        self.app.shutdown()
        turtle.clearscreen()  # Nettoie l'écran de jeu pour une éventuelle nouvelle partie

        return self.win.get_replay_choice()  # Retourne si les joueurs veulent rejouer

if __name__ == '__main__':
    # CODE PRINCIPAL DU JEU ICI
    g = Game(json_file='empty_world_start.json', selected_cards=5)
    g.start_game()
    save_data(g.game)  # sauvegarde les résultats du jeu dans un fichier
