from math import cos, radians, sin
from ascii_grid import AsciiGrid
from pygame import math as m
from settings import GRAVITY as G, WATER_K_VAL as K,WATER_LEVEL, grid_to_screen, screen_to_grid, GRID_DIMENSIONS as DIMS

GRAV = m.Vector2(0,G) #pos down

class Harpoon:
    def __init__(self, player, x, y, init_vel: m.Vector2):
        self.screen_pos = m.Vector2(x,y)
        self.pos = screen_to_grid(x,y)
        self.player = player
        self.texture = AsciiGrid(1,1,self.pos[0],self.pos[1])
        self.texture.set_texture("O",self.player+1)
        self.vel = init_vel.copy()

        self.exploded = False
        self.is_active = True

    def _calc_acceleration(self):
        if (self.pos[1] < WATER_LEVEL):
            return GRAV
        vmag = self.vel.length()
        drag = -K * vmag * self.vel
        buoyancy = m.Vector2(0,-2.7)
        accel = GRAV+buoyancy+drag
        return accel


    def update(self):
        if self.is_active:
            self.vel += self._calc_acceleration()

            self.screen_pos += self.vel
            self.pos = screen_to_grid(self.screen_pos.x, self.screen_pos.y)


            if (self.vel.length_squared() < 0.4 and (self.pos[1] == WATER_LEVEL or self.pos[1] == WATER_LEVEL -1)):
                self.vel = m.Vector2(0,0)
                self.pos = [self.pos[0],WATER_LEVEL-1]
                self.is_active = False

    def display(self, grid: AsciiGrid):
        # print("cannon",self.pos[0],self.pos[1])
        grid.blit(self.texture,self.pos[0],self.pos[1])

    def off_screen_x(self):
        return self.pos[0] < 0  or self.pos[0] >= DIMS[0]

    def above_screen(self):
        return self.pos[1] < 0

    def below_screen(self):
        return self.pos[1] >= DIMS[1]

    def should_remove(self):
        return self.exploded or self.off_screen_x() #or self.below_screen()