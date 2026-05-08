from random import randint
import time

width = 800
height = 600
center_ =width / 2
center_y = height / 2

game_over = False
finalized = False
garden_happy = True
fangflower_collision = False

time_elapsed = 0
start_time = time.time()

cow = Actor("cow")
cow.pos = 100, 500

flower_list = []
wilted_list = []
fangflower_list = []
fangflower_vy_list = []
fangflower_vx_list = []

def draw():
    global game_over,time_elapsed
    if not game_over:           
        screen.clear()
        screen.blit("garden",(0,0))
        cow.draw()
        for flower in flower_list:
            flower.draw()
        for fangflower in fangflower_list:
            fangflower.draw()
        time_elapsed = int(time.time() - start_time)
        screen.draw.text(
            "garden happy for: " +
            str(time_elapsed) + " seconds",
            topleft=(10, 10),color="black"
        )
    else:
        if not finalized:
            finalize_game()
            cow.draw()
            screen.draw.text(
                "garden happy for: " +
                str(time_elapsed) + " seconds",
                topleft=(10, 10), color="black"
            )
        if(not garden_happy):
            screen.draw.text(
                "GARDEN UNHAPPY- GAME OVER!", color="black",
                topleft=(10, 50)
            )
            finalized = True
        else:
            screen.draw.text(
                "fangflower attack - game over!"color="black",
                topleft=(10, 50)    
            )
            finalized = True
    return
def new_flower():
  global flower_list,wilted_list
    flower_new = Actor("flower")
  flower_new.pos = randint(50, width - 50), randint(50, height - 50)
    flower_list.append(flower_new)
    wilted_list.append("happy")
  return

def new_flowers():
   global game_over
    if not game_over:
      new_flower()
    clock.schedule(add_flowers, 4)
    return

def check_wilted():
    global wilted_list,garden_,game_over
