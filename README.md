
# TurtleTankFighter 
  **TurtleTankFighter** est un projet en python de fin de deuxième année prépa CSI à l'ISEN Ouest.
  Il a été réalisé en collaboration avec _Hugo Landais_ et est inspiré du jeu _Roborally_.  
 
## Installation
  
- Vous n'avez qu'à télécharger le projet en zip et l'extraire dans un dossier.

- Vous pouvez également cloner le repo avec  
``git clone https://gitea.mrqt.fr/Leonard/A2Game.git``
  
## Utilisation  
Pour jouer, lancez simplement le fichier ``start_game.py`` dans la dernière version de python possible.

Si vous le souhaitez vous pouvez éditer le fichier ``empty_world_start.json`` afin d'éditer la situation par défaut. Cela comprend:
- Les paramètres des joueurs(vie, couleur, position, ...)
- Le plateau de jeu par défaut (``h`` pour les trous, ``i`` pour la glace, ``w`` pour les murs et ``e`` pour le sol)
- Le deck de cartes sous le format ``(carte, puissance)``

Il est également possible d'éditer le nombre de trous, murs et glaces générés aléatoirement avec les paramètres ``holes``, ``walls`` et ``ices`` présentes en haut du fichier ``main.py``.



## Auteurs et remerciements
Le projet a été réalisé par
- Hugo Landais
- Léonard Savary


Le fichier ``robot_turtle.py`` est basé sur le fichier du même nom du projet Roborally, fourni par l'ISEN Ouest.
 
