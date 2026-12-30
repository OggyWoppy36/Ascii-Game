from ascii_grid import AsciiGrid
from pygame.key import get_pressed as get_pressed_keys
from pygame import K_LEFT, K_RIGHT, K_a, K_d
from load_ascii import load_ascii
from settings import grid_to_screen, res_path, MOUSE as mouse
from aimer import Aimer
from harpoon import Harpoon


RIGHT = 0
LEFT = 1

STRINGS = [None]*2
CANNON_OFFSET = [(0,0)]*2

STRINGS[RIGHT], width, height = load_ascii(res_path("res/AsciiArt/Ship/side-right"))
SIZE = (width, height)
CANNON_OFFSET[RIGHT] = (11,2)

STRINGS[LEFT],_,_ = load_ascii(res_path("res/AsciiArt/Ship/side-left"))
CANNON_OFFSET[LEFT] = (0,2)

CANNON_BLIT_POS = ((9,2),(0,2))


CANNON_END_OFF = [
    # RIGHT (dir 0)
    [(2, 0), (2, 0), (2, 1)],
    # LEFT (dir 1)
    [(0, 0), (0, 0), (0, 1)]
]

CANNON_TEXTS = [[None for _ in range(3)] for _ in range(2)]
for dir in range(2):
    for ang in range(3):
        cannon_str, _, _ = load_ascii((res_path(f"res/AsciiArt/Ship/Cannon/{dir}-{ang}")))
        CANNON_TEXTS[dir][ang] = AsciiGrid(3, 2, 0 if dir == LEFT else 9, 2)
        CANNON_TEXTS[dir][ang].set_texture(cannon_str, 10)

BLANK_3X2 = AsciiGrid(3, 2)
BLANK_3X2.set_texture("@@@@@@", 7)


class Ship:
    def __init__(self, x, y, player=1):
        self.x = x
        self.y = y
        self.player = player
        self.harpoon = None
        self.textures = [None]*2
        for i in range(2):
            self.textures[i] = AsciiGrid(SIZE[0], SIZE[1], self.x, self.y)
            self.textures[i].set_texture(STRINGS[i], 8)
            self.textures[i].set_col(5+i, 0, self.player+1)
            sx = 5+i
            sy = 1
            for j in range(3):
                self.textures[i].set_col(sx,sy,1)
                self.textures[i].set_col(sx,3,1)
                sy += 1
                sx += 1 if i==0 else -1


        _, cy = CANNON_OFFSET[0]
        for i in range(3):
            cx, _ = CANNON_OFFSET[0]
            self.textures[0].set_col(i+cx-2, cy+1, 10)
            cx, _ = CANNON_OFFSET[1]
            self.textures[1].set_col(i+cx, cy+1, 10)

        self.dir = RIGHT

    def get_cannon_pos(self):
        return self.x + CANNON_OFFSET[self.dir][0], self.y + CANNON_OFFSET[self.dir][1]

    def display(self, grid: AsciiGrid):
        cent_x = self.x
        cent_y = self.y
        grid.blit(self.textures[self.dir], cent_x, cent_y)
        self.aimer.display(grid)

        if self.harpoon is not None:
            self.harpoon.display(grid)

    def move(self, vec):
        self.x += vec[0]
        self.y += vec[1]
        for text in self.textures:
            text.move(vec[0], vec[1])
        self.aimer.set_pos(self.get_cannon_pos())
        self.aimer.update(force_update=True)


class PlayerShip(Ship):
    def __init__(self, x, y):
        super().__init__(x, y, player=1)
        self.cannon_ang = 1
        self.aimer = Aimer(self.get_cannon_pos(), self.dir)
        self.canmove = True
        self.cannon_text = CANNON_TEXTS[self.dir][self.cannon_ang]

    def get_cannon_pos(self):
        blit_x, blit_y = CANNON_BLIT_POS[self.dir]
        local_x, local_y = CANNON_END_OFF[self.dir][self.cannon_ang]
        return self.x + blit_x + local_x, self.y + blit_y + local_y

    def shoot_harpoon(self):
        x, y = self.get_cannon_pos()
        screenx, screeny = grid_to_screen(x, y)
        self.harpoon = Harpoon(self.player, screenx, screeny, self.aimer.get_init_vel())

    def update_aimer(self):
        self.aimer.set_side(self.dir)
        self.aimer.set_pos(self.get_cannon_pos())
        if self.harpoon is None:
            self.aimer.update()

        if self.harpoon is not None and self.harpoon.should_remove():
            self.harpoon = None

        if mouse.double_clicked and self.harpoon is None and self.aimer.init_vel_mag_sq() >= 0.005:
            self.shoot_harpoon()
            self.aimer.reset()



        if self.harpoon is not None:
            self.harpoon.update()
            if not self.harpoon.is_active and mouse.is_held():
                if (self.harpoon.pull(self.get_cannon_pos())):
                    self.harpoon = None

    def update_texture(self):
        for i in range(2):
            self.textures[i].blit(BLANK_3X2, CANNON_BLIT_POS[i][0], CANNON_BLIT_POS[i][1])

        vel = self.aimer.get_init_vel()

        if (vel.magnitude_squared() > 0.001):
            angle = abs(vel.as_polar()[1])

            up_margin = 10
            low_margin = 25
            if abs(angle-90) <= up_margin:
                self.cannon_ang = 0
            elif angle <= low_margin or angle >= 180-low_margin:
                self.cannon_ang = 2
            else:
                self.cannon_ang = 1

        self.cannon_text = CANNON_TEXTS[self.dir][self.cannon_ang]
        blit_x, blit_y = CANNON_BLIT_POS[self.dir]
        self.textures[self.dir].blit(self.cannon_text, blit_x, blit_y)

    def update(self):
        self.canmove = self.harpoon is None
        if self.canmove:
            keys = get_pressed_keys()
            self.moved = True
            if keys[K_LEFT] or keys[K_a]:
                self.dir = LEFT
                self.move((-1, 0))
            elif keys[K_RIGHT] or keys[K_d]:
                self.dir = RIGHT
                self.move((1, 0))
            else:
                self.moved = False

        self.update_aimer()
        if self.aimer.change_ship_dir != None and self.moved == False:
            self.dir = self.aimer.change_ship_dir

        self.update_texture()



