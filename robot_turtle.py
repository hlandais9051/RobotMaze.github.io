import random
import turtle
import json

#partie sauvegarde JSON
def save_data(data, filename='output.json'):
    with open(filename, 'w') as f:
        json.dump(data, f)

def load_data(filename='output.json'):
    with open(filename) as f:
        modified_data = json.load(f)
        return modified_data

#partie turtle
def create_turtle_interface(size = 192, tile_size=32, bgpic ='example_world_384.gif' ):
    turtle.title("Robot Maze ")
    turtle.setup(width=1.0, height=(0.96 * 2/3), startx=0, starty=0)
    canvas = turtle.getcanvas()
    root = canvas.winfo_toplevel()
    root.overrideredirect(True)
    turtle.bgcolor('white')
    turtle.bgpic(bgpic)

def create_turtles(game):
    turtles = []
    for player in game['players'] :
        _, robot = player
        turtles.append(Robot_Turtle(color=robot['color'],x=robot['x'],y=robot['y'],direction=robot['direction']))

    return turtles

class Robot_Turtle():
    def __init__(self, color="black", x=0, y=0, direction = 0,  tile_size=32, tiles=12):
        '''
        A robot Turtle contains a turtle, it spawns the turtle and controls it
        :param color: custom color from "red", "blue", "green" etc...
        :param x: x starting position
        :param y: y starting position

        :param tile_size: size of one tile in the world
        :param tiles: number of tiles in a row
        '''
        self.turtle = turtle.Turtle() # new Turtle
        self.turtle.up() # no drawings
        turtle.register_shape("tank", (
        (14, 0), (14, 1), (10, 1), (10, 12), (14, 12), (14, 14), (-14, 14), (-14, 14), (-12, 12), (-12, -12),
        (-14, -12), (-14, -14), (14, -14), (14, -12), (10, -12), (10, -1), (14, -1), (14, 0)))

        self.turtle.tilt(90) # turn shape facing east by default
        self.turtle.shape("tank") #change the shape
        self.turtle.st() #shows the shape
        self.turtle.color(color) #change color
        self.x = x # coordinates
        self.y= y
        self.direction=direction
        self.tile_size=tile_size
        self.tiles =tiles
        self.turtle.setpos(self.tile_size*(-(self.tiles-1)/2+(self.x-1)),self.tile_size*(-(self.tiles-1)/2+(self.y-1))) # starting position
        self.turtle.setheading(direction*90) # 0 = EAST, 1= NORTH, 2 = WEST, 3= SOUTH (counterclockwise)

    def move(self, robot):
        self.x = robot['x']
        self.y = robot['y']
        self.direction = robot['direction']
        self.turtle.goto(self.tile_size*(-(self.tiles-1)/2+(self.x-1)),self.tile_size*(-(self.tiles-1)/2+(self.y-1))) # starting position
        self.turtle.setheading(self.direction*90) # 0 = EAST, 1= NORTH, 2 = WEST, 3= SOUTH (counterclockwise)

    def left(self):
        '''
        turns 90° left
        '''
        self.turtle.left(90)

    def right(self):
        '''
        turns 90° right
        '''
        self.turtle.right(90)

    def uturn(self):
        self.turtle.right(180)

    def forward(self, n=1):
        self.turtle.forward(self.tile_size*n)

    def backward(self):
        self.turtle.forward(-self.tile_size)

    #TODO convertir la position de la turtle en 0...13
    def i(self):
        return self.turtle.position[0]

    def __repr__(self):
        directions=['EAST', 'NORTH', 'WEST', 'SOUTH']
        x, y = self.turtle.pos()
        return f"robot : ({str(self.turtle.color()[0])} : {self.x}, {self.y}, {directions[self.direction]})"



if __name__ == '__main__':
    '''
    Tests the class
    '''
    turtle.title("Robot Maze ")
    size = 192
    tile_size=32
    turtle.setup(width=size * 2 + 30, height=size * 2 + 30)
    turtle.bgpic('empty_world_384.gif')

    colors = ["red", "green", "blue", "orange", "purple", "pink", "yellow", "brown"]
    robots=[]
    for r in range(8):
        robots.append(Robot_Turtle(x=random.randint(0,11),y=random.randint(0,11),color=colors[r]))

    robots[0].forward(2)
    robots[1].uturn()
    robots[2].left()
    robots[3].right()
    robots[0].forward(2)
    robots[5].backward()

    turtle.exitonclick()