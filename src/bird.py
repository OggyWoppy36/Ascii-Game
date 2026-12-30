import random as rand
from ascii_grid import AsciiGrid
from settings import BIRD_LOW,BIRD_HIGH, GRID_DIMENSIONS, BIRD_VEL_MIN as V_MIN, BIRD_VEL_MAX as V_MAX, grid_to_screen, screen_to_grid
from pygame import math as m

WIDTH = GRID_DIMENSIONS[0]


class Bird:
    def __init__(self):
        self.dir = -1 if rand.random() < 0.5 else 1

        y = rand.randint(BIRD_HIGH,BIRD_LOW)
        x = -5 if self.dir > 0 else WIDTH+5
        self.pos = [x,y]
        self.screen_pos = grid_to_screen(x,y)

        v_mag = V_MIN + rand.random()*V_MAX
        self.vel = m.Vector2(v_mag*self.dir,0)

        self.texture = AsciiGrid(1,1,self.pos[0],self.pos[1])
        self.texture.set_texture("V",1)
        self.timer = 0
        self.caught = False

    def check_collision(self, harpoon_pos):
        dx = abs(harpoon_pos[0] - self.pos[0])
        dy = abs(harpoon_pos[1] - self.pos[1])
        if (dx <= 1 and dy <= 1):
            self.caught = True

    def update(self, harpoon):
        self.screen_pos += self.vel
        r = rand.random()
        self.timer -= 1
        if (r < 0.01):
            self.screen_pos.y -= 4
            self.texture.set_texture("A",1)
            self.timer = 10
        elif (r < 0.02):
            self.screen_pos.y += 4
            self.texture.set_texture("_",1)
            self.timer = 10
        elif (self.timer <= 0):
            self.texture.set_texture("V",1)
        if harpoon is not None: self.check_collision(harpoon.pos)
        self.pos = screen_to_grid(self.screen_pos.x,self.screen_pos.y)

    def display(self, grid):
        grid.blit(self.texture,self.pos[0],self.pos[1])
