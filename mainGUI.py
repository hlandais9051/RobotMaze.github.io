from PySide6 import QtCore
from PySide6.QtWidgets import QApplication, QWidget, QHBoxLayout, QPushButton, QVBoxLayout, QLabel
from PySide6.QtGui import QIcon, QFont
from PySide6.QtCore import QSize, Qt

# Taille des cartes dans l'interface (90% de la taille originale)
cardSize = [int(0.9*94), int(0.9*140)]

class CardWidget(QWidget):
    """
    Widget gérant l'affichage et l'interaction avec les cartes du jeu.

    Cette classe crée un panneau horizontal contenant les cartes jouables,
    gère leur sélection et leur retrait lors du choix du joueur.

    Attributes:
        cards (list): Liste des cartes disponibles [[QPushButton, [nom, puissance]], ...]
        selected_cards (list): Liste des cartes sélectionnées [[nom, puissance], ...]
        main_window (MainWidget): Référence vers la fenêtre principale
        layout (QHBoxLayout): Layout horizontal pour l'affichage des cartes
    """

    def __init__(self, cards = [], parent=None):
        """
        Initialise le widget d'affichage des cartes.

        Args:
            cards (list): Liste des cartes à afficher [[nom, puissance], ...]
            parent (MainWidget): Widget parent (fenêtre principale)
        """
        super().__init__(parent)
        self.setFixedHeight(160)  # Hauteur fixe pour le panneau de cartes
        self.cards = []  # Liste des cartes actuellement affichées
        self.selected_cards = []  # Liste des cartes sélectionnées
        self.main_window = parent
        self.layout = QHBoxLayout()

        # Si des cartes sont fournies, les trie par puissance et les affiche
        if cards:
            cards = sorted(cards, key=lambda card: card[1])
            for c in cards:
                # Création du bouton pour chaque carte
                card = QPushButton()
                card.setIcon(QIcon(f"./assets/{c[0]}.jpg"))
                card.setIconSize(QSize(cardSize[0], cardSize[1]))
                card.setFixedSize(cardSize[0], cardSize[1])
                # Connexion du clic à la fonction de sélection
                card.clicked.connect(lambda _, value=c: self.button_clicked(value))
                self.layout.addWidget(card)
                self.cards.append([card, c])

        # Configuration finale du layout
        self.layout.setAlignment(Qt.AlignCenter)
        self.setLayout(self.layout)

    def button_clicked(self, card_value):
        """
        Gère la sélection d'une carte par le joueur.
        Retire la carte du panneau et l'ajoute aux cartes sélectionnées.

        Args:
            card_value (list): Information de la carte cliquée [nom, puissance]
        """
        for card_info in self.cards[:]:
            if card_info[1] == card_value:
                # Retire le bouton de la carte de l'interface
                card_widget = card_info[0]
                self.layout.removeWidget(card_widget)
                card_widget.setParent(None)
                card_widget.deleteLater()
                # Met à jour les listes de cartes
                self.cards.remove(card_info)
                self.selected_cards.append(card_value)
                break
        # Notifie la fenêtre principale du changement
        if self.main_window:
            self.main_window.cards_selection_changed(len(self.selected_cards))

    def add_card_back(self, card_value):
        """
        Remet une carte dans le panneau (utilisé pour la fonction d'annulation).

        Args:
            card_value (list): Information de la carte à remettre [nom, puissance]
        """
        # Création d'un nouveau bouton pour la carte
        card = QPushButton()
        # Configure l'apparence de la carte avec son image
        card.setIcon(QIcon(f"./assets/{card_value[0]}.jpg"))
        card.setIconSize(QSize(cardSize[0], cardSize[1]))
        card.setFixedSize(cardSize[0], cardSize[1])
        # Connecte le clic à la fonction de sélection
        card.clicked.connect(lambda _, value=card_value: self.button_clicked(value))
        # Ajoute la carte au layout et à la liste des cartes disponibles
        self.layout.addWidget(card)
        self.cards.append([card, card_value])

    def get_selected_cards(self):
        """
        Retourne la liste des cartes sélectionnées dans l'ordre.

        Returns:
            list: Liste des cartes sélectionnées [[nom, puissance], ...]
        """
        return self.selected_cards

class MainWidget(QWidget):
    """
    Widget principal de l'interface graphique du jeu.
    Gère l'affichage et la sélection des cartes, ainsi que l'écran de victoire.

    Attributes:
        undo_button (QPushButton): Bouton pour annuler la dernière sélection
        selected_cards (int): Nombre de cartes à sélectionner par tour
        buttons_panel (CardWidget): Panel contenant les cartes jouables
        validate_button (QPushButton): Bouton pour valider la sélection
        close_button (QPushButton): Bouton pour fermer le jeu
        play_button (QPushButton): Bouton pour rejouer
    """

    def __init__(self, game_name: str = "", selected_cards=5):
        """
        Initialise le widget principal.

        Args:
            game_name (str): Nom du jeu à afficher dans la barre de titre
            selected_cards (int): Nombre de cartes que le joueur doit sélectionner par tour
        """
        super().__init__()
        self.undo_button = None  # Bouton pour annuler la dernière sélection
        self.selected_cards = selected_cards  # Nombre de cartes à sélectionner

        # Configuration de la fenêtre principale
        self.setWindowTitle(game_name + " | Votre jeu de cartes")  # Titre de la fenêtre
        # Récupération des dimensions de l'écran pour positionner la fenêtre
        screen_geometry = QApplication.primaryScreen().availableGeometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        # Définition de la taille de la fenêtre (largeur totale, 1/3 de la hauteur)
        self.setFixedSize(screen_width, screen_height // 3)
        # Positionnement de la fenêtre en bas de l'écran
        self.move(0, screen_height * 2 // 3)
        # Suppression de la barre de titre de la fenêtre
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint, True)

        # Création du panneau contenant les cartes
        self.buttons_panel = CardWidget(parent=self)

        # Configuration du label de titre "Vos cartes"
        self.label = QLabel("Vos cartes")
        self.label.setFont(QFont("Roboto", 14))  # Police et taille du texte
        self.label.setAlignment(Qt.AlignCenter)  # Centrage du texte
        self.label.setVisible(False)  # Caché par défaut
        self.label.setContentsMargins(0, 0, 0, 20)  # Marge en bas du label

        # Configuration du bouton de validation
        self.validate_button = QPushButton("  Valider")
        self.validate_button.setFixedSize(300, 100)  # Taille fixe du bouton
        self.validate_button.setFont(QFont("Roboto", 18, QFont.Bold))  # Police en gras
        self.validate_button.setStyleSheet("background-color: green; color: white")  # Style visuel
        self.validate_button.clicked.connect(self.validate_order)  # Connection à la fonction de validation
        self.validate_button.setVisible(False)  # Caché par défaut
        self.validate_button.setEnabled(False)  # Désactivé par défaut
        # Ajout de l'icône de confirmation
        self.validate_button.setIcon(QIcon(f"./assets/confirm.png"))
        self.validate_button.setIconSize(QSize(50, 50))

        # Configuration des boutons de fin de partie
        # Bouton pour quitter le jeu
        self.close_button = QPushButton()
        self.close_button.setFixedSize(80, 80)  # Taille carrée
        self.close_button.setIcon(QIcon(f"./assets/close.png"))  # Icône de fermeture
        self.close_button.setIconSize(QSize(50, 50))
        self.close_button.setStyleSheet("background-color: red; color: white")  # Style rouge

        # Bouton pour rejouer
        self.play_button = QPushButton()
        self.play_button.setFixedSize(80, 80)  # Taille carrée
        self.play_button.setIcon(QIcon(f"./assets/replay.png"))  # Icône de replay
        self.play_button.setIconSize(QSize(50, 50))
        self.play_button.setStyleSheet("background-color: blue; color: white")  # Style bleu

        # Connection des boutons à la fonction de choix
        self.close_button.clicked.connect(lambda _, value="close": self.replay_choice(value))
        self.play_button.clicked.connect(lambda _, value="replay": self.replay_choice(value))

        # Configuration du label montrant l'ordre des cartes sélectionnées
        self.selected_label = QLabel("Ordre sélectionné : ")
        self.selected_label.setFont(QFont("Roboto", 10))  # Police plus petite
        self.selected_label.setVisible(False)  # Caché par défaut

        # Configuration du layout principal vertical
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignTop)  # Alignement en haut
        # Ajout des widgets principaux
        self.layout.addWidget(self.label)
        self.layout.addWidget(self.validate_button, alignment=Qt.AlignHCenter)
        # Application du layout à la fenêtre
        self.setLayout(self.layout)
        # Affichage de la fenêtre
        self.show()

    def show_cards(self, cards):
        """
        Affiche les cartes disponibles pour le joueur.

        Args:
            cards (list): Liste des cartes à afficher sous forme [[nom, puissance], ...]
        """
        # Crée un nouveau panel de cartes avec les cartes fournies
        self.buttons_panel = CardWidget(cards, self)
        # Ajoute le panel et le label d'ordre au layout
        self.layout.addWidget(self.buttons_panel)
        self.layout.addWidget(self.selected_label)
        # Rend visible les éléments de l'interface
        self.label.setVisible(True)
        self.selected_label.setVisible(True)

    def validate_order(self):
        """
        Valide la sélection de cartes actuelle et ferme l'interface de sélection.

        Returns:
            list: Liste des cartes sélectionnées dans l'ordre
        """
        # Retire les widgets de l'interface
        self.layout.removeWidget(self.buttons_panel)
        self.layout.removeWidget(self.selected_label)
        # Cache les éléments qui ne sont plus nécessaires
        self.label.setVisible(False)
        self.selected_label.setVisible(False)
        # Désactive le bouton d'annulation
        self.undo_button.setStyleSheet("background-color: gray")
        self.undo_button.setEnabled(False)
        # Cache le bouton de validation
        self.validate_button.setVisible(False)
        # Ferme la fenêtre de sélection et retourne les cartes choisies
        QApplication.exit()
        return self.buttons_panel.get_selected_cards()

    def replay_choice(self, value):
        """
        Enregistre le choix de rejouer ou non et ferme la fenêtre.

        Args:
            value (str): 'replay' pour rejouer, 'close' pour quitter
        """
        # Stocke le choix et ferme la fenêtre
        self.replay = value
        QApplication.exit()

    def get_replay_choice(self):
        """
        Retourne le choix de l'utilisateur concernant la relance d'une partie.

        Returns:
            str: 'replay' pour rejouer, 'close' pour quitter
        """
        return self.replay

    def undo_selection(self):
        """
        Annule la dernière sélection de carte et la remet dans le panel de cartes disponibles.
        Gestion du bouton "Annuler" qui permet de revenir en arrière dans ses choix.
        """
        if self.selected_cards_list:
            # Récupère la dernière carte sélectionnée
            last_card = self.selected_cards_list.pop()
            # Remet la carte dans le panel
            self.buttons_panel.add_card_back(last_card)
            # Met à jour la liste des cartes sélectionnées
            self.buttons_panel.selected_cards = self.selected_cards_list.copy()
            # Met à jour l'interface
            self.cards_selection_changed(len(self.selected_cards_list))

    def update_selected_display(self):
        """
        Met à jour l'affichage de l'ordre des cartes sélectionnées.
        Affiche les cartes dans l'ordre de sélection avec des flèches entre elles.
        """
        # Récupère toutes les cartes sélectionnées
        selected = self.buttons_panel.get_selected_cards()
        # Crée une chaîne avec les noms des cartes séparés par des flèches
        display = " → ".join([card[0] for card in selected])
        # Met à jour le texte du label
        self.selected_label.setText(f"Ordre sélectionné : {display}")

    def cards_selection_changed(self, nb_selected):
        """
        Gère les changements d'interface suite à une modification de la sélection de cartes.

        Args:
            nb_selected (int): Nombre de cartes actuellement sélectionnées
        """
        # Met à jour la liste des cartes sélectionnées
        self.selected_cards_list = self.buttons_panel.get_selected_cards()
        # Met à jour l'affichage de l'ordre
        self.update_selected_display()

        # Gestion de l'affichage selon le nombre de cartes sélectionnées
        if nb_selected == self.selected_cards:
            # Si toutes les cartes sont sélectionnées
            self.buttons_panel.setVisible(False)  # Cache le panel de cartes
            self.validate_button.setVisible(True)  # Affiche le bouton de validation
            self.validate_button.setEnabled(True)  # Active le bouton de validation
        else:
            # Si la sélection n'est pas complète
            self.buttons_panel.setVisible(True)  # Montre le panel de cartes
            self.validate_button.setEnabled(False)  # Désactive le bouton de validation
            self.validate_button.setVisible(False)  # Cache le bouton de validation

        # Configuration du bouton d'annulation
        if nb_selected > 0:
            # Création d'un nouveau bouton d'annulation avec un espace pour l'icône
            self.undo_button = QPushButton("  Annuler", self)  # Le double espace permet d'aligner le texte avec l'icône

            # Configuration de la taille et position
            self.undo_button.setFixedSize(150, 60)  # Dimensions fixes pour une apparence cohérente
            self.undo_button.move(10, 10)  # Positionnement en haut à gauche pour une meilleure visibilité

            # Connection à la fonction d'annulation
            self.undo_button.clicked.connect(self.undo_selection)  # Appelle undo_selection quand le bouton est cliqué

            # Personnalisation de l'apparence
            self.undo_button.setFont(QFont("Roboto", 12, QFont.Bold))  # Police en gras pour une meilleure lisibilité
            self.undo_button.setStyleSheet("background-color: red; color: white")  # Style rouge pour indiquer une action d'annulation

            # Configuration de l'icône
            self.undo_button.setIcon(QIcon(f"./assets/undo.png"))  # Ajout de l'icône "undo"
            self.undo_button.setIconSize(QSize(50, 50))  # Taille de l'icône proportionnelle au bouton

            # Affichage du bouton
            self.undo_button.setVisible(True)  # Rend le bouton visible une fois complètement configuré
        else:
            # Si aucune carte n'est sélectionnée
            self.undo_button.setEnabled(False)  # Désactive le bouton car rien à annuler

    def victory(self, name):
        """
        Affiche l'écran de victoire avec les boutons pour rejouer ou quitter.
        """
        # Configuration du message de victoire
        self.label.setText(f"{name[1]}a gagné la partie")
        self.label.setVisible(True)
        # Centre le contenu de la fenêtre
        self.layout.setAlignment(Qt.AlignCenter)
        # Définit la police du message
        self.label.setFont(QFont("Roboto", 20, QFont.Bold))

        # Ajoute les boutons de fin de partie
        self.layout.addWidget(self.play_button, alignment=Qt.AlignHCenter)  # Bouton rejouer
        self.layout.addWidget(self.close_button, alignment=Qt.AlignHCenter)  # Bouton quitter


if __name__ == "__main__":
    app = QApplication([])
    win = MainWidget("Le projet A2", [["F3", 300], ["F2", 200], ["F1", 108], ["L", 80], ["F3", 299], ["R", 90], ["F1", 106], ["U", 52], ["B", 54]])
    app.exec()
