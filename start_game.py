from main import Game
from robot_turtle import save_data

if __name__ == '__main__':
    replay_code = "replay"
    # CODE PRINCIPAL DU JEU ICI
    while replay_code == "replay":
        g = Game(json_file='empty_world_start.json', selected_cards=5)
        replay_code = g.start_game()
        save_data(g.game)  # sauvegarde éventuellement les résultats du jeu dans un fichier
        del g
