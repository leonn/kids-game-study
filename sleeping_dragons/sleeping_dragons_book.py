import math
try:
    import pgzrun
    from pgzero.actor import Actor
except Exception:
    print("pgzero is required to run this script. Install with: pip install pgzero")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pgzrun = None
        Actor = None
try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
WIDTH = 800
HEIGHT = 600
center_x = WIDTH / 2
center_y = HEIGHT / 2
center =(center_x, center_y)
font_color =(0,  0, 0)
egg_target = 20
hero_start =(200,300)
attack_distance = 200
dragon_wake_time = 2
egg_hide_time = 2
move_distance = 5

lives = 3
eggs_collected = 0
game_over = False
game_complete = False
reset_required = False

easy_lair = {
    "dragon": Actor("dragon-asleep", pos=(600, 100)),
    "eggs": Actor("one-egg", pos=(400, 100)),
    "egg_count": 1,
    "egg_hidden":False,
    "egg_hide_counter": 0,
    "sleep_length": 10,
    "sleep_counter": 0,
    "wake_counter": 0,
}

medium_lair = {
    "dragon": Actor("dragon-asleep", pos=(400, 300)),
    "eggs":Actor("dragon-asleep", pos=(400, 300)),
    "egg_count": 2,
    "egg_hidden": False,
    "egg_hide_counter": 0,
    "sleep_length": 7,
    "sleep_counter": 0,
    "wake_counter": 0
}

hard_lair = {
    "dragon": Actor("dragon-asleep", pos=(600, 500)),
    "eggs": Actor("three-eggs", pos=(400, 500)),
    "egg_count": 3,
    "egg_hidden": False,
    "egg_hide_counter": 0,
    "sleep_length": 4,
    "sleep_counter": 0,
    "wake_counter": 0
}

lairs = [easy_lair, medium_lair, hard_lair]
hero= Actor("hero", pos=hero_start)

def draw():
    global lairs, eggs_collected, lives, game_complete
    screen.clear()
    screen.blit("lair2", (0, 0))
    if game_over:
        screen.draw.text("Game Over! Press R to Restart", color=font_color, fontsize=60, center=center)
    elif game_complete:
        screen.draw.text("You Collected All Eggs! You Win!", color=font_color, fontsize=60, center=center)
    else:
        hero.draw()
        draw_lairs(lairs)
        draw_counters(eggs_collected, lives)

def draw_lairs(lairs):
    for lair in lairs:
        lair["dragon"].draw()
        if not lair["egg_hidden"]:
            lair["eggs"].draw()

def draw_counters(eggs_collected, lives):
    screen.blit("egg-count", (0, HEIGHT - 30))
    screen.draw.text(f"x {eggs_collected}", color=font_color, fontsize=40, pos=(30, HEIGHT - 30))
    screen.blit("life-count", (60, HEIGHT - 30))
    screen.draw.text(f"x {lives}", color=font_color, fontsize=40, pos=(90, HEIGHT - 30))

def update():
    if keyboard.right:
        hero.x += move_distance
        if hero.x > WIDTH:
            hero.x = WIDTH
    if keyboard.left:
        hero.x -= move_distance
        if hero.x < 0:
            hero.x = 0
    if keyboard.down:
        hero.y += move_distance
        if hero.y > HEIGHT:
            hero.y = HEIGHT
    if keyboard.up:
        hero.y -= move_distance
        if hero.y < 0:
            hero.y = 0
    check_for_collisions()

def check_for_collisions():
    global lairs, eggs_collected, lives, reset_required, game_complete
    for lair in lairs:
        if lair["egg_hidden"] == False:
            check_egg_collision(lair)
        if lair["dragon"].image == "dragon-awake" and reset_required == False:
            check_dragon_collision(lair)

def check_egg_collision(lair):
    global eggs_collected, game_complete
    if hero.colliderect(lair["eggs"]):
        eggs_collected += lair["egg_count"]
        lair["egg_hidden"] = True
        if eggs_collected >= egg_target:
            game_complete = True

def check_dragon_collision(lair):
    x_distance = hero.x - lair["dragon"].x
    y_distance = hero.y - lair["dragon"].y
    distance = math.hypot(x_distance + y_distance)

    if distance < attack_distance:
        handle_dragon_colision()

def handle_dragon_colision():
    global reset_required
    reset_required = True
    animate(hero, pos=hero_start, on_finished=subtract_life)


def subtract_life():
    global lives, reset_required, game_over
    lives -= 1
    reset_required = False
    if lives <= 0:
        game_over = True


def update_lairs():
    global lairs, hero, lives
    for lair in lairs:
        dragon = lair["dragon"]
        if dragon.image == "dragon-asleep":
          update_sleeping_dragon(lair)
        elif dragon.image == "dragon-awake":
          update_waking_dragon(lair)   
        update_egg(lair)

def update_sleeping_dragon(lair):
    if lair["sleep_counter"] >= lair["sleep_length"]:
        lair["dragon"].image = "dragon-awake"
        lair["sleep_counter"] = 0
    else:
        lair["sleep_counter"] += 1

def update_waking_dragon(lair):
    if lair["wake_counter"] >= dragon_wake_time:
        lair["dragon"].image = "dragon-asleep"
        lair["wake_counter"] = 0
    else:
        lair["wake_counter"] += 1

def update_egg(lair):
    if lair["egg_hidden"]:
        if lair["egg_hide_counter"] >= egg_hide_time:
            lair["egg_hidden"] = False
            lair["egg_hide_counter"] = 0
        else:
            lair["egg_hide_counter"] += 1

clock.schedule_interval(update_lairs, 1)

pgzrun.go()