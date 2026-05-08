"""
Kraken - simple starter game using pgzero/pygame

Run with:
    pgzrun kraken_game/kraken.py

Controls:
    Arrow keys / WASD - move ship
    Space - fire cannon
    P - open/close shop (pause)
    1/2/3 - buy upgrades in shop when open

Notes:
 - Place images in the `kraken_game/images/` folder with names like:
   ship.png, treasure.png, iceberg.png, pirate.png, kraken.png to use Actors.
 - Place audio files in `kraken_game/audio/`.
 - Requires pgzero (pip install pgzero).
"""

import math
import random
import json
import os
import traceback

try:
    from pgzero.actor import Actor
    import pgzrun
    from pgzero.clock import clock
except Exception:
    print("pgzero is required to run this script. Install with: pip install pgzero")

# Screen
WIDTH = 900
HEIGHT = 600

# Game state
ship = {
    "x": WIDTH // 2,
    "y": HEIGHT - 80,
    "speed": 250.0,  # pixels per second
    "health": 5,
    "coins": 0,
}

bullets = []  # dicts: {x,y,vx,vy}
pirates = []  # enemies
treasures = []
icebergs = []
bosses = []
islands = []

ship_kill_count = 0
island_kill_counts = []
notifications = []

shop_open = False
game_over = False

# Save file inside the game folder
SAVE_FILE = os.path.join(os.path.dirname(__file__), "kraken_save.json")


def log_exception(e: Exception):
    """Log exception traceback to a file and print a short message."""
    tb = traceback.format_exc()
    try:
        with open(os.path.join(os.path.dirname(__file__), "error.log"), "a") as f:
            f.write("\n--- Exception ---\n")
            f.write(tb)
    except Exception:
        pass
    print("An error occurred. Details written to kraken_game/error.log")
    print(tb)


def save_game():
    data = {"coins": ship["coins"], "speed": ship["speed"], "health": ship["health"]}
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f)
    except Exception:
        pass


def load_game():
    if not os.path.exists(SAVE_FILE):
        return
    try:
        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
        ship["coins"] = data.get("coins", ship["coins"])
        ship["speed"] = data.get("speed", ship["speed"])
        ship["health"] = data.get("health", ship["health"])
    except Exception:
        pass


def _draw_filled_polygon(points, color):
    """Draw a filled polygon using screen.draw if available, else using pygame."""
    try:
        screen.draw.filled_polygon(points, color)
    except Exception:
        try:
            import pygame
            pygame.draw.polygon(screen.surface, color, points)
        except Exception:
            pass


def _draw_filled_rect(rect_tuple, color):
    try:
        screen.draw.filled_rect(rect_tuple, color)
    except Exception:
        try:
            import pygame
            (x, y), (w, h) = rect_tuple
            pygame.draw.rect(screen.surface, color, pygame.Rect(int(x), int(y), int(w), int(h)))
        except Exception:
            pass


def _draw_filled_circle(center, radius, color):
    try:
        screen.draw.filled_circle(center, radius, color)
    except Exception:
        try:
            import pygame
            pygame.draw.circle(screen.surface, color, (int(center[0]), int(center[1])), int(radius))
        except Exception:
            pass



def spawn_treasure():
    # sometimes spawn treasure on an island
    if islands and random.random() < 0.5:
        isld = random.choice(islands)
        x = random.randint(isld["x"] - isld["r"] + 8, isld["x"] + isld["r"] - 8)
        y = random.randint(isld["y"] - isld["r"] + 8, isld["y"] + isld["r"] - 8)
    else:
        x = random.randint(40, WIDTH - 40)
        y = random.randint(40, HEIGHT - 200)
    treasures.append({"x": x, "y": y, "value": random.choice([5, 10, 15])})


def spawn_iceberg():
    x = random.randint(40, WIDTH - 40)
    y = random.randint(40, HEIGHT - 300)
    size = random.randint(20, 60)
    icebergs.append({"x": x, "y": y, "size": size})


def spawn_island():
    # Create an island with a radius and some trees and coins
    radius = random.randint(50, 90)
    x = random.randint(radius + 40, WIDTH - radius - 40)
    y = random.randint(radius + 60, HEIGHT - 220)
    island = {"x": x, "y": y, "r": radius}
    islands.append(island)
    island_kill_counts.append(0)
    # place a few coins on the island
    for _ in range(random.randint(1, 4)):
        cx = random.randint(x - radius + 8, x + radius - 8)
        cy = random.randint(y - radius + 8, y + radius - 8)
        treasures.append({"x": cx, "y": cy, "value": random.choice([5, 10])})


def spawn_pirate():
    # occasionally spawn near a random island
    spawn_on_island = False
    if islands and random.random() < 0.25:
        spawn_on_island = True
        island_idx = random.randrange(len(islands))
        isld = islands[island_idx]
        # spawn pirate at island edge
        angle = random.random() * math.pi * 2
        x = int(isld["x"] + math.cos(angle) * (isld["r"] + 8))
        y = int(isld["y"] + math.sin(angle) * (isld["r"] + 8))
    else:
        x = random.choice([random.randint(-50, -10), random.randint(WIDTH + 10, WIDTH + 50)])
    y = random.randint(60, HEIGHT - 200)
    vx = -80 if x > WIDTH else 80
    pirates.append({"x": x, "y": y, "vx": vx, "hp": 2, "spawn_island": (islands and spawn_on_island and island_idx if spawn_on_island else None)})


def spawn_boss():
    # default boss at center top
    bosses.append({"x": WIDTH // 2, "y": 100, "vx": 80, "hp": 20, "timer": 0})


def spawn_boss_at(location=None, island_idx=None):
    """Spawn a boss at the given location: 'ship' or 'island' with island_idx.
    If none supplied, spawn at top center."""
    if location == 'ship':
        x = ship['x']
        y = max(80, ship['y'] - 120)
    elif location == 'island' and island_idx is not None and island_idx < len(islands):
        isld = islands[island_idx]
        x = isld['x']
        y = max(80, isld['y'] - (isld['r'] + 20))
    else:
        x = WIDTH // 2
        y = 100
    bosses.append({"x": x, "y": y, "vx": 90 if random.random() < 0.5 else -90, "hp": 25, "timer": 0})


def spawn_coin():
    """Spawn a single coin every 10 seconds.
    Prefer to appear near the ship; sometimes spawn on an island.
    """
    try:
        # often near ship
        if islands and random.random() < 0.35:
            isld = random.choice(islands)
            cx = random.randint(isld["x"] - isld["r"] + 8, isld["x"] + isld["r"] - 8)
            cy = random.randint(isld["y"] - isld["r"] + 8, isld["y"] + isld["r"] - 8)
        else:
            # place near the ship if possible
            sx = ship.get("x", WIDTH // 2)
            sy = ship.get("y", HEIGHT - 80)
            cx = int(sx + random.randint(-48, 48))
            cy = int(sy - random.randint(28, 64))
            # clamp into world
            cx = max(20, min(WIDTH - 20, cx))
            cy = max(20, min(HEIGHT - 100, cy))
        value = random.choice([1, 5, 10])
        treasures.append({"x": cx, "y": cy, "value": value})
        notify(f"A coin appeared (+{value})!")
    except Exception as e:
        log_exception(e)


def record_pirate_kill(p):
    """Classify where a pirate died (ship or island) and update counters; spawn bosses when needed."""
    global ship_kill_count
    try:
        # ship kill
        dist_ship = math.hypot(p["x"] - ship["x"], p["y"] - ship["y"])
        if dist_ship < 50:
            ship_kill_count += 1
            print(f"Pirate killed near ship. ship_kill_count={ship_kill_count}")
            if ship_kill_count >= 2:
                msg = "Boss spawned at ship!"
                print(msg)
                notify(msg)
                spawn_boss_at(location='ship')
                ship_kill_count = 0
            return
        # island kills
        for idx, isld in enumerate(islands):
            dist_isld = math.hypot(p["x"] - isld["x"], p["y"] - isld["y"])
            if dist_isld <= (isld["r"] + 20):
                island_kill_counts[idx] += 1
                print(f"Pirate killed near island {idx}. island_kill_counts[{idx}]={island_kill_counts[idx]}")
                if island_kill_counts[idx] >= 2:
                    msg = f"Boss spawned at island {idx}!"
                    print(msg)
                    notify(msg)
                    spawn_boss_at(location='island', island_idx=idx)
                    island_kill_counts[idx] = 0
                return
    except Exception as e:
        log_exception(e)


def notify(text, duration=3.0):
    notifications.append({"text": text, "ttl": duration})


def update(dt):
    global game_over
    # If running outside pgzrun, keyboard isn't available; skip update.
    if 'keyboard' not in globals():
        return
    if game_over or shop_open:
        # when shop open, game paused
        return

    # movement
    dx = 0
    dy = 0
    if keyboard.left or keyboard.a:
        dx -= 1
    if keyboard.right or keyboard.d:
        dx += 1
    if keyboard.up or keyboard.w:
        dy -= 1
    if keyboard.down or keyboard.s:
        dy += 1

    if dx != 0 or dy != 0:
        norm = math.hypot(dx, dy)
        ship["x"] += int((dx / norm) * ship["speed"] * dt)
        ship["y"] += int((dy / norm) * ship["speed"] * dt)

    # clamp
    ship["x"] = max(20, min(WIDTH - 20, ship["x"]))
    ship["y"] = max(20, min(HEIGHT - 20, ship["y"]))

    # bullets
    for b in bullets[:]:
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        if b["x"] < -50 or b["x"] > WIDTH + 50 or b["y"] < -50 or b["y"] > HEIGHT + 50:
            bullets.remove(b)

    # pirates
    for p in pirates[:]:
        # simple homing: move a bit toward ship
        dirx = ship["x"] - p["x"]
        diry = ship["y"] - p["y"]
        dist = math.hypot(dirx, diry) or 1
        p["x"] += (dirx / dist) * 60 * dt
        p["y"] += (diry / dist) * 40 * dt

        # collide with ship
        if math.hypot(p["x"] - ship["x"], p["y"] - ship["y"]) < 30:
            ship["health"] -= 1
            try:
                    pirates.remove(p)
            except ValueError:
                pass
            if ship["health"] <= 0:
                # record death at ship
                try:
                    record_pirate_kill(p)
                except Exception:
                    pass
                game_over = True

    # bosses
    for b in bosses[:]:
        b["x"] += b["vx"] * dt
        if b["x"] < 80 or b["x"] > WIDTH - 80:
            b["vx"] *= -1
        b["timer"] += dt
        # boss occasionally fires (spawn a pirate)
        if b["timer"] > 3:
            spawn_pirate()
            b["timer"] = 0

    # collisions: bullets vs pirates
    for b in bullets[:]:
        for p in pirates[:]:
            if math.hypot(b["x"] - p["x"], b["y"] - p["y"]) < 25:
                p["hp"] -= 1
                if b in bullets:
                    bullets.remove(b)
                if p["hp"] <= 0:
                    try:
                        pirates.remove(p)
                        ship["coins"] += 5
                        record_pirate_kill(p)
                    except ValueError:
                        pass
                break

        for bo in bosses[:]:
            if math.hypot(b["x"] - bo["x"], b["y"] - bo["y"]) < 40:
                bo["hp"] -= 1
                if b in bullets:
                    bullets.remove(b)
                if bo["hp"] <= 0:
                    try:
                        bosses.remove(bo)
                        ship["coins"] += 100
                    except ValueError:
                        pass
                break

    # collect treasures
    for t in treasures[:]:
        if math.hypot(t["x"] - ship["x"], t["y"] - ship["y"]) < 30:
            ship["coins"] += t["value"]
            try:
                treasures.remove(t)
            except ValueError:
                pass

    # update notifications (independent of treasures list)
    for n in notifications[:]:
        n["ttl"] -= dt
        if n["ttl"] <= 0:
            try:
                notifications.remove(n)
            except ValueError:
                pass


def on_key_down(key):
    global shop_open
    # If running out of pgzrun, keys is not defined; ignore input.
    if 'keys' not in globals():
        return
    try:
        if key == keys.SPACE:
            # fire bullet
            bullets.append({"x": ship["x"], "y": ship["y"] - 20, "vx": 0, "vy": -400})
        elif key == keys.P:
            shop_open = not shop_open
            if not shop_open:
                save_game()
        elif shop_open and key == keys.K_1:
            # buy speed upgrade
            if ship["coins"] >= 30:
                ship["coins"] -= 30
                ship["speed"] += 50
        elif shop_open and key == keys.K_2:
            if ship["coins"] >= 50:
                ship["coins"] -= 50
                ship["health"] += 1
        elif shop_open and key == keys.K_3:
            if ship["coins"] >= 120:
                ship["coins"] -= 120
                spawn_boss()
    except Exception as e:
        log_exception(e)


def draw():
    # draw only when run with pgzrun (which injects 'screen')
    if 'screen' not in globals():
        return
    try:
        # Fill background in a way that's compatible with different pgzero versions.
        bg = (20, 40, 90)
        if hasattr(screen, "surface"):
            try:
                screen.surface.fill(bg)
            except Exception:
                pass
        else:
            try:
                screen.fill(bg)
            except Exception:
                # fallback: clear if available
                try:
                    screen.clear()
                except Exception:
                    pass

        # draw treasures
        # islands
        for idx, isld in enumerate(islands):
            # island base
            _draw_filled_circle((isld["x"], isld["y"]), isld["r"], (30, 120, 30))
            # simple trees
            num_trees = max(1, int(isld["r"] / 30))
            for t_i in range(num_trees):
                angle = t_i * (2 * math.pi / num_trees)
                tx = int(isld["x"] + math.cos(angle) * (isld["r"] - 12))
                ty = int(isld["y"] + math.sin(angle) * (isld["r"] - 18))
                # trunk
                _draw_filled_rect(((tx - 3, ty + 6), (6, 8)), (100, 60, 20))
                # foliage (triangle)
                poly = [(tx, ty - 12), (tx - 10, ty + 4), (tx + 10, ty + 4)]
                _draw_filled_polygon(poly, (20, 160, 20))

        for t in treasures:
            _draw_filled_circle((t["x"], t["y"]), 8, (255, 215, 0))
            screen.draw.text(str(t["value"]), (t["x"] - 8, t["y"] - 22), color=(255, 255, 255))

        # icebergs
        for ic in icebergs:
            _draw_filled_polygon(
                [(ic["x"] - ic["size"], ic["y"]), (ic["x"] + ic["size"], ic["y"]), (ic["x"], ic["y"] - ic["size"])],
                (240, 248, 255),
            )

        # pirates
        for p in pirates:
            _draw_filled_rect(((p["x"] - 12, p["y"] - 12), (24, 24)), (180, 30, 30))

        # bosses
        for b in bosses:
            _draw_filled_circle((b["x"], b["y"]), 36, (80, 0, 80))
            screen.draw.text(f"HP:{b['hp']}", (b["x"] - 24, b["y"] - 60), color=(255, 255, 255))

        # bullets
        for bl in bullets:
            _draw_filled_rect(((bl["x"] - 3, bl["y"] - 8), (6, 12)), (255, 240, 60))

        # draw ship (simple triangle)
        x = ship["x"]
        y = ship["y"]
        ship_poly = [(x, y - 16), (x - 14, y + 12), (x + 14, y + 12)]
        _draw_filled_polygon(ship_poly, (40, 200, 240))
        screen.draw.text(f"HP:{ship['health']}", (10, 10), color=(255, 255, 255))
        screen.draw.text(f"Coins:{ship['coins']}", (10, 30), color=(255, 255, 0))

        if shop_open:
            _draw_filled_rect(((WIDTH // 2 - 200, HEIGHT // 2 - 140), (400, 280)), (10, 10, 40))
            screen.draw.text("SHOP (press P to close)", (WIDTH // 2 - 140, HEIGHT // 2 - 120), color=(255, 255, 255))
            screen.draw.text("1) +Speed (30 coins)", (WIDTH // 2 - 140, HEIGHT // 2 - 80), color=(200, 200, 255))
            screen.draw.text("2) +Health (50 coins)", (WIDTH // 2 - 140, HEIGHT // 2 - 40), color=(200, 200, 255))
            screen.draw.text("3) Spawn Boss (120 coins)", (WIDTH // 2 - 140, HEIGHT // 2), color=(200, 200, 255))

        if game_over:
            screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2), fontsize=64, color=(255, 20, 20))
        # Debug overlay: show kill counts
        screen.draw.text(f"Ship kills: {ship_kill_count}", (WIDTH - 220, 10), color=(255, 255, 255))
        for idx, c in enumerate(island_kill_counts):
            screen.draw.text(f"Island {idx} kills: {c}", (WIDTH - 220, 30 + idx * 18), color=(200, 200, 255))
        # notifications
        for i, n in enumerate(notifications):
            screen.draw.text(n["text"], (10, HEIGHT - 24 - i * 18), color=(255, 255, 100))
    except Exception as e:
        log_exception(e)


# Spawners
try:
    clock.schedule_interval(lambda: spawn_treasure(), 6.0)
    clock.schedule_interval(lambda: spawn_iceberg(), 4.0)
    clock.schedule_interval(lambda: spawn_pirate(), 5.0)
    clock.schedule_interval(lambda: spawn_island(), 20.0)
    clock.schedule_interval(lambda: spawn_coin(), 10.0)
except Exception:
    # running outside pgzero/clock context; ignore scheduling
    pass

load_game()
# spawn a few islands at start
for _ in range(2):
    spawn_island()


if __name__ == "__main__":
    # Prefer running with pgzrun; if not available show helpful instructions
    # instead of crashing or leaving a window open briefly.
    try:
        pgzrun.go()
    except Exception as e:
        print("Please run this game using the pgzrun runner (install with: pip install pgzero).")
        print("Or run the provided 'run.sh' script in this folder which will try to install pgzero and launch the game.")
        print("Detailed error:", repr(e))
