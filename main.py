import pygame
import random
import json
import os

pygame.init()

WIDTH, HEIGHT = 400, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 Racer")

clock = pygame.time.Clock()

# ---------------- files ----------------
SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"

# ---------------- default data ----------------
settings = {
    "sound": True,
    "difficulty": 1,
    "car_color": [0, 255, 0]
}

if os.path.exists(SETTINGS_FILE):
    settings = json.load(open(SETTINGS_FILE))

def save_settings():
    json.dump(settings, open(SETTINGS_FILE, "w"))

leaderboard = []
if os.path.exists(LEADERBOARD_FILE):
    leaderboard = json.load(open(LEADERBOARD_FILE, "r"))

def save_score(name, score):
    leaderboard.append({"name": name, "score": score})
    leaderboard.sort(key=lambda x: x["score"], reverse=True)
    json.dump(leaderboard[:10], open(LEADERBOARD_FILE, "w"))

# ---------------- player ----------------
player = pygame.Rect(180, 600, 40, 60)

# ---------------- game vars ----------------
state = "menu"
speed = 5
score = 0
distance = 0
name = ""

enemies = []
items = []

shield = False
nitro_timer = 0

font = pygame.font.SysFont("Arial", 24)

# ---------------- spawn ----------------
def spawn_enemy():
    x = random.randint(0, WIDTH-40)
    enemies.append(pygame.Rect(x, -60, 40, 60))

def spawn_item():
    x = random.randint(0, WIDTH-30)
    items.append((pygame.Rect(x, -30, 30, 30), random.choice(["nitro","shield","repair"])))

# ---------------- reset ----------------
def reset():
    global enemies, items, score, distance, shield, nitro_timer
    enemies = []
    items = []
    score = 0
    distance = 0
    shield = False
    nitro_timer = 0
    player.x = 180

# ---------------- menu ----------------
def draw_menu():
    screen.fill((20,20,20))
    screen.blit(font.render("TSIS3 RACE", True, (255,255,255)), (120,200))
    screen.blit(font.render("ENTER - Start", True, (255,255,255)), (120,300))
    screen.blit(font.render("L - Leaderboard", True, (255,255,255)), (120,350))
    screen.blit(font.render("S - Settings", True, (255,255,255)), (120,400))

# ---------------- leaderboard ----------------
def draw_leaderboard():
    screen.fill((0,0,0))
    y = 50
    screen.blit(font.render("LEADERBOARD", True, (255,255,0)), (120,10))
    for i, s in enumerate(leaderboard[:10]):
        screen.blit(font.render(f"{i+1}. {s['name']} {s['score']}", True, (255,255,255)), (80,y))
        y += 40
    screen.blit(font.render("B - back", True, (255,255,255)), (120,600))

# ---------------- game ----------------
def draw_game():
    screen.fill((30,30,30))

    pygame.draw.rect(screen, settings["car_color"], player)

    for e in enemies:
        pygame.draw.rect(screen, (255,0,0), e)

    for it, t in items:
        color = (0,255,255) if t=="nitro" else (255,255,0) if t=="shield" else (0,255,0)
        pygame.draw.rect(screen, color, it)

    screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,10))
    screen.blit(font.render(f"Dist: {distance}", True, (255,255,255)), (10,40))

    if shield:
        screen.blit(font.render("SHIELD", True, (0,255,255)), (300,10))

# ---------------- main loop ----------------
running = True

while running:

    clock.tick(60)

    # -------- spawn logic --------
    if state == "game":
        if random.randint(1, 30) == 1:
            spawn_enemy()
        if random.randint(1, 60) == 1:
            spawn_item()

    # -------- events --------
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if state == "menu":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    reset()
                    state = "game"
                if event.key == pygame.K_l:
                    state = "leaderboard"
                if event.key == pygame.K_s:
                    state = "settings"

        elif state == "leaderboard":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_b:
                    state = "menu"

        elif state == "game":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player.x -= 20
                if event.key == pygame.K_RIGHT:
                    player.x += 20

    # -------- game logic --------
    if state == "game":

        distance += 1
        score += 1

        # movement
        for e in enemies:
            e.y += speed
            if e.colliderect(player):
                if shield:
                    shield = False
                    enemies.remove(e)
                else:
                    state = "menu"
                    save_score(name or "Player", score)

        for it in items[:]:
            it[0].y += speed
            if it[0].colliderect(player):
                if it[1] == "shield":
                    shield = True
                elif it[1] == "nitro":
                    speed = 10
                    nitro_timer = 120
                elif it[1] == "repair":
                    score += 50
                items.remove(it)

        if nitro_timer > 0:
            nitro_timer -= 1
        else:
            speed = 5 + settings["difficulty"]

    # -------- draw --------
    if state == "menu":
        draw_menu()
    elif state == "leaderboard":
        draw_leaderboard()
    elif state == "game":
        draw_game()

    pygame.display.update()

pygame.quit()