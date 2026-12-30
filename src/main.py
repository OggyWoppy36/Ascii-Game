import pygame
from ascii_grid import AsciiGrid
from settings import res_path,FRAMERATE,SCREEN_DIMENSIONS as SCREEN_DIMS, FONT_SIZE, CHAR_WIDTH, GRID_DIMENSIONS as GRID_DIMS, COLOR_PALETTE, MOUSE as mouse
from ship import PlayerShip
from bird import Bird
import random


pygame.display.init()
pygame.font.init()
screen = pygame.display.set_mode(SCREEN_DIMS)
font = pygame.Font(res_path("res/CONSOLA.TTF"), FONT_SIZE)
pygame.display.set_caption("Ascii Renderer")
clock = pygame.time.Clock()

screen_grid = AsciiGrid(GRID_DIMS[0], GRID_DIMS[1])
sea = AsciiGrid(screen_grid.width, screen_grid.height-25, 0, 25)
sea.set_texture("~"*(sea.width*sea.height),6)
sea.set_texture("".join(random.choices("SRHGB",k=(sea.width*sea.height))),6)
for x in range(sea.width):
    sea.set(x,0,"S",6)

sky = AsciiGrid(screen_grid.width, 25, 0, 0)
sky.set_texture("@" * sky.width*sky.height, 7)
player = PlayerShip(30,20)
birds = []
birds.append(Bird())

def render(grid):
    for y in range(grid.height):
        for x in range(grid.width):
            char, col_idx = grid.get(x, y)
            if char != '\x00' and char != ' ' and char != 't':
                color = COLOR_PALETTE[col_idx % len(COLOR_PALETTE)]
                text_surface = font.render(char, True, color)
                screen.blit(text_surface, (x * CHAR_WIDTH, y * FONT_SIZE))
            
def draw_line(grid: AsciiGrid, a, b, col):
    x=a[0]
    y=a[1]
    dx = abs(b[0] - a[0])
    dy = -abs(b[1] - a[1])
    sx = 1 if a[0] < b[0] else -1
    sy = 1 if a[1] < b[1] else -1
    err = dx + dy  # Error value e_xy
    print("drawin" + str(dx))
    while x >= 0 and y >= 0 and x < GRID_DIMS[0] and y < GRID_DIMS[1]:
        if x == b[0] and y == b[1]:
            break

        grid.set(x,y,"#",col)
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


    



running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    mouse.update()    
    
    screen.fill(pygame.Color(20,20,80))
    
    screen_grid.blit(sea)
    screen_grid.blit(sky)
    player.update()
    if player.harpoon is not None:
        draw_line(screen_grid,player.get_cannon_pos(),player.harpoon.pos,1)
    player.display(screen_grid)

    for bird in birds:
        bird.update(player.harpoon)
        bird.display(screen_grid)
    
    
    render(screen_grid)
    #pygame.draw.aaline(screen,"red",(ship.aimer.screen_pos[0],ship.aimer.screen_pos[1]),(ship.aimer.screen_pos[0]+ship.aimer.init_vel_vec.x,ship.aimer.screen_pos[1]+ship.aimer.init_vel_vec.y),3)
    pygame.display.flip()
    clock.tick(FRAMERATE)

pygame.quit()
