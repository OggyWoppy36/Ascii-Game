from math import cos, radians, sin
from ascii_grid import AsciiGrid
from pygame import math as m
from settings import GRAVITY as G, WATER_K_VAL as K,WATER_LEVEL,PULL_TIME, grid_to_screen, screen_to_grid, GRID_DIMENSIONS as DIMS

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


            if (self.vel.length_squared() < 1 and (self.pos[1] == WATER_LEVEL or self.pos[1] == WATER_LEVEL -1)):
                self.vel = m.Vector2(0,0)
                self.pos = [self.pos[0],WATER_LEVEL-1]
                v = grid_to_screen(self.pos[0],self.pos[1])
                self.screen_pos = m.Vector2(v[0],v[1])
                self.is_active = False
                self.firstCall = True

    def pull(self,cannon_pos):
        dx = (cannon_pos[0] - self.pos[0])
        #if (self.firstCall):
        self.pull_speed = max(10,12*abs(dx)/PULL_TIME)
            #self.firstCall = False
        dir = 1 if dx > 0 else -1
        if (abs(dx) >= self.pull_speed):
            self.screen_pos.x += dir*self.pull_speed
            self.pos = screen_to_grid(self.screen_pos.x, self.screen_pos.y)
        elif (abs(dx) == 0):
            self.pos = (cannon_pos[0],cannon_pos[1])
            v = grid_to_screen(self.pos[0],self.pos[1])
            self.screen_pos = m.Vector2(v[0],v[1])
            return True
        else:
            self.pos = (cannon_pos[0],cannon_pos[1]+1)
            v = grid_to_screen(self.pos[0],self.pos[1])
            self.screen_pos = m.Vector2(v[0],v[1])
        return False
        
    def calc_char_dir(self):
        ang = self.vel.as_polar()[1]
        if (ang <= -135 or ang > 135):
            return "<"
        elif (-135 < ang <= -45):
            return "^"
        elif (-45 < ang <= 45):
            return ">"
        elif (45 < ang <= 135):
            return "V"
        else:
            return "%"





    def display(self, grid: AsciiGrid):
        # print("cannon",self.pos[0],self.pos[1])
        self.texture.set(0,0,self.calc_char_dir(),self.player+1)
        grid.blit(self.texture,self.pos[0],self.pos[1])

    def off_screen_x(self):
        return self.pos[0] < 0  or self.pos[0] >= DIMS[0]

    def above_screen(self):
        return self.pos[1] < 0

    def below_screen(self):
        return self.pos[1] >= DIMS[1]

    def should_remove(self):
        return self.exploded #or self.off_screen_x() #or self.below_screen()