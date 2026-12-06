import pygame
from pygame.locals import *
import random
import os
import math
import array

from persistence import (
    load_leaderboard,
    save_score,
    load_settings,
    save_settings
)

BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

pygame.mixer.pre_init(
    frequency=44100,
    size=-16,
    channels=1,
    buffer=512
)

pygame.init()

# Create coin collection sound
def create_coin_sound():
    sample_rate = 44100
    duration = 0.15
    frequency = 880

    samples = array.array("h")

    for i in range(int(sample_rate * duration)):
        value = int(
            10000 * math.sin(
                2 * math.pi * frequency * i / sample_rate
            )
        )
        samples.append(value)

    return pygame.mixer.Sound(buffer=samples)

# Initialize the coin collection sound
coin_sound = create_coin_sound()

width = 450
height = 600
LANES = [75, 225, 375]
"""surface"""
screen = pygame.display.set_mode((width,height))

running = True

# Load saved game settings
settings = load_settings()

class player_car(pygame.sprite.Sprite):
    def __init__(self,path = "player_car.png"):
        super().__init__()
        image_path = os.path.join(ASSETS_DIR, path)
        imported_image = pygame.image.load(image_path)
        self.image = pygame.transform.scale(imported_image,(width//6,height//4))

        #Apply selected car color
        if settings["car_color"] == "blue":
            self.image.fill((80, 120, 255), special_flags=pygame.BLEND_MULT)

        elif settings["car_color"] == "green":
            self.image.fill((80, 220, 80), special_flags=pygame.BLEND_MULT)

        self.rect = self.image.get_rect()
        self.rect.center = (225, 550)
    
    def move(self):
        button = pygame.key.get_pressed()

        global oil_slow_until, nitro_until

        move_speed = 5

        # Oil slows down the player
        if pygame.time.get_ticks() < oil_slow_until:
            move_speed = 2

        # Nitro increases movement speed
        if pygame.time.get_ticks() < nitro_until:
            move_speed = 9    

        if button[K_a]:
            self.rect.centerx -= move_speed
        elif button[K_d]:
            self.rect.centerx += move_speed

        #boundaries:
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > width:
            self.rect.right = width

class red_car(pygame.sprite.Sprite):
    def __init__(self, path = "enemy_car.png"):
        super().__init__()
        image_path = os.path.join(ASSETS_DIR, path)
        self.image = pygame.transform.scale(pygame.image.load(image_path), (width//6, height//4))
        self.rect = self.image.get_rect()
        self.rect.centerx = random.choice(LANES)
        self.score = 0

    def move(self, speed = 10, traffic_group = None):
        self.rect.centery += speed

        if self.rect.top > height:
            spawn_y = -100

            #Fined lanes where no other cars is too close 
            safe_lanes = []

            for lane in LANES:
                safe = True

                if traffic_group:
                    for other in traffic_group:
                        if other != self:
                            if other.rect.centerx == lane:
                                if abs(other.rect.centery - spawn_y) < 180:
                                    safe = False

                if safe:
                    safe_lanes.append(lane)

            #Respawn only if a safe lane is available
            if safe_lanes:
                self.rect.centerx = random.choice(safe_lanes)
                self.rect.centery = spawn_y
                self.score += 10   

# Road obstacle class
class road_obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.kind = random.choice(["barrier", "oil"])

        self.image = pygame.Surface((55, 30), pygame.SRCALPHA)

        if self.kind == "barrier":
            pygame.draw.rect(
                self.image, (255, 140, 0),
                (0, 0, 55, 30)
            )
        else:
            pygame.draw.ellipse(
                self.image, (30, 30, 30),
                (0, 5, 55, 20)
            )

        self.rect = self.image.get_rect()
        self.respawn()

    def respawn(self):
        self.kind = random.choice(["barrier", "oil"])

        self.image.fill((0, 0, 0, 0))

        if self.kind == "barrier":
            pygame.draw.rect(
                self.image, (255, 140, 0),
                (0, 0, 55, 30)
            )
        else:
            pygame.draw.ellipse(
                self.image, (30, 30, 30),
                (0, 5, 55, 20)
            )

        self.rect.centerx = random.choice(LANES)
        self.rect.centery = random.randint(-500, -100)

        #Random horizontal direction
        self.direction = random.choice([-1, 1])

    def move(self):
        #Move obstacle down
        self.rect.centery += 3

        #Move obstacle horizontally
        if self.kind == "barrier":
            self.rect.centerx += self.direction * 2

            #Change direction at road boundaries
            if self.rect.left < 0 or self.rect.right > width:
                self.direction *= -1

        #Respawn after leaving the screen
        if self.rect.top > height:
            self.respawn()                                         

# Power-up class
class power_up(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((35, 35), pygame.SRCALPHA)
        self.rect = self.image.get_rect()

        self.respawn()

    # Create a random power-up
    def respawn(self):
        self.kind = random.choice(["nitro", "shield", "repair"])

        self.image.fill((0, 0, 0, 0))

        if self.kind == "nitro":
            color = (0, 150, 255)  # Blue

        elif self.kind == "shield":
            color = (0, 220, 100)  # Green

        else:
            color = (255, 220, 0)  # Yellow

        pygame.draw.circle(self.image, color, (17, 17), 16)

        self.rect.centerx = random.choice(LANES)
        self.rect.centery = random.randint(-700, -100)

    # Move power-up down
    def move(self):
        self.rect.centery += 3

        if self.rect.top > height:
            self.respawn()

class background:
    def __init__(self, path = "road.png"):
        image_path = os.path.join(ASSETS_DIR, path)
        imported_image = pygame.image.load(image_path)
        self.image = pygame.transform.scale(imported_image,(width,height//2))
        rect1 = self.image.get_rect()
        rect2 = self.image.get_rect()
        rect3 = self.image.get_rect()

        rect2.centery += height//2
        rect3.centery += height

        self.rectangles = []
        self.rectangles.append(rect1)
        self.rectangles.append(rect2)
        self.rectangles.append(rect3)

    #монеты двигаются вниз с дорогой, если они покидают экран, то появляются в случайной позиции сверху
    def draw(self):
        for rectangle in self.rectangles:
            screen.blit(self.image,rectangle)

    def move(self):
        for rectangle in self.rectangles:
            if rectangle.centery > 750:
                rectangle.centery = -150
            rectangle.centery += 3

# Coin class with different values
class coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        self.rect = self.image.get_rect()

        self.respawn()

    # монета с разными цветами и значениями
    def create_coin(self):
        self.image.fill((0, 0, 0, 0))

        self.value = random.choices(
            [1, 3, 5],
            weights=[60, 30, 10]
        )[0]

        if self.value == 1:
            color = (180, 120, 50)  # бронза
        elif self.value == 3:
            color = (192, 192, 192)  # серебро
        else:
            color =(255, 215, 0) # золотой

        pygame.draw.circle(self.image, color, (12, 12), 11)
        pygame.draw.circle(self.image, (255, 255, 150), (12, 12), 7)

    # Place coin at a random position on the road
    def respawn(self):
        self.create_coin()
        self.rect.centerx = random.randint(20, width - 20)
        self.rect.centery = random.randint(-600, -50)

    # Move coin down with the road
    def move(self):
        self.rect.centery += 3

        # Respawn when coin leaves the screen
        if self.rect.top > height:
            self.respawn()

# Username input screen
def get_username():
    username = ""
    input_active = True

    font = pygame.font.SysFont("arial", 28)
    title_font = pygame.font.SysFont("arial", 36)

    while input_active:
        screen.fill((30, 30, 30))

        title = title_font.render(
            "Enter your name:",
            True,
            (255, 255, 255)
        )
        screen.blit(title, (width // 2 - 140, 200))

        name_text = font.render(
            username + "|",
            True,
            (255, 215, 0)
        )
        name_rect = name_text.get_rect()
        name_rect.center = (width // 2, 280)
        screen.blit(name_text, name_rect)

        info = font.render(
            "Press ENTER to start",
            True,
            (180, 180, 180)
        )
        info_rect = info.get_rect()
        info_rect.center = (width // 2, 350)
        screen.blit(info, info_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and username.strip():
                    input_active = False

                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.unicode.isprintable() and len(username) < 15:
                    username += event.unicode

        pygame.display.flip()
        pygame.time.Clock().tick(30)

    return username.strip()

# Leaderboard screen
def show_leaderboard():
    leaderboard = load_leaderboard()

    screen.fill((25, 25, 45))

    title_font = pygame.font.SysFont("arial", 36)
    text_font = pygame.font.SysFont("arial", 22)

    title = title_font.render(
        "LEADERBOARD - TOP 10",
        True,
        (255, 215, 0)
    )
    title_rect = title.get_rect()
    title_rect.center = (width // 2, 70)
    screen.blit(title, title_rect)

    for index, player in enumerate(leaderboard):
        text = text_font.render(
            f"{index + 1}. {player['username']} - {player['score']}",
            True,
            (255, 255, 255)
        )
        screen.blit(text, (70, 130 + index * 35))

    info = text_font.render(
        "Press any key to continue",
        True,
        (180, 180, 180)
    )
    info_rect = info.get_rect()
    info_rect.center = (width // 2, 550)
    screen.blit(info, info_rect)

    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                waiting = False

# Settings screen
def settings_menu():
    title_font = pygame.font.SysFont("arial", 36)
    text_font = pygame.font.SysFont("arial", 24)

    sound_button = pygame.Rect(100, 200, 250, 50)
    color_button = pygame.Rect(100, 280, 250, 50)
    difficulty_button = pygame.Rect(100, 360, 250, 50)
    back_button = pygame.Rect(125, 460, 200, 50)

    settings_running = True

    while settings_running:
        screen.fill((25, 25, 45))

        title = title_font.render("SETTINGS", True, (255, 215, 0))
        screen.blit(title, title.get_rect(center=(width // 2, 100)))

        sound_text = text_font.render(
            "Sound: " + ("ON" if settings["sound"] else "OFF"),
            True, (255, 255, 255)
        )

        color_text = text_font.render(
            "Car color: " + settings["car_color"].upper(),
            True, (255, 255, 255)
        )

        difficulty_text = text_font.render(
            "Difficulty: " + settings["difficulty"].upper(),
            True, (255, 255, 255)
        )

        back_text = text_font.render("BACK", True, (255, 255, 255))

        for button in [sound_button, color_button, difficulty_button, back_button]:
            pygame.draw.rect(screen, (50, 90, 150), button)

        screen.blit(sound_text, sound_text.get_rect(center=sound_button.center))
        screen.blit(color_text, color_text.get_rect(center=color_button.center))
        screen.blit(difficulty_text, difficulty_text.get_rect(center=difficulty_button.center))
        screen.blit(back_text, back_text.get_rect(center=back_button.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.MOUSEBUTTONDOWN:
                if sound_button.collidepoint(event.pos):
                    settings["sound"] = not settings["sound"]
                    save_settings(settings)

                elif color_button.collidepoint(event.pos):
                    colors = ["red", "blue", "green"]
                    current = colors.index(settings["car_color"])
                    settings["car_color"] = colors[(current + 1) % len(colors)]
                    save_settings(settings)

                elif difficulty_button.collidepoint(event.pos):
                    levels = ["easy", "normal", "hard"]
                    current = levels.index(settings["difficulty"])
                    settings["difficulty"] = levels[(current + 1) % len(levels)]
                    save_settings(settings)

                elif back_button.collidepoint(event.pos):
                    settings_running = False

        pygame.display.flip()
        pygame.time.Clock().tick(30)

# Main menu
def main_menu():
    menu_font = pygame.font.SysFont("arial", 32)
    title_font = pygame.font.SysFont("arial", 42)

    start_button = pygame.Rect(125, 250, 200, 55)
    leaderboard_button = pygame.Rect(75, 330, 300, 55)
    settings_button = pygame.Rect(125, 410, 200, 55)

    menu_running = True

    while menu_running:
        screen.fill((25, 25, 45))

        title = title_font.render(
            "RACER GAME",
            True,
            (255, 215, 0)
        )
        title_rect = title.get_rect()
        title_rect.center = (width // 2, 130)
        screen.blit(title, title_rect)

        pygame.draw.rect(screen, (30, 150, 70), start_button)
        pygame.draw.rect(screen, (50, 90, 180), leaderboard_button)
        pygame.draw.rect(screen, (180, 120, 30), settings_button)

        start_text = menu_font.render("START GAME", True, (255, 255, 255))
        leaderboard_text = menu_font.render("LEADERBOARD", True, (255, 255, 255))
        settings_text = menu_font.render("SETTINGS", True, (255, 255, 255))

        screen.blit(start_text, start_text.get_rect(center=start_button.center))
        screen.blit(leaderboard_text, leaderboard_text.get_rect(center=leaderboard_button.center))
        screen.blit(settings_text, settings_text.get_rect(center=settings_button.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos):
                    menu_running = False

                elif leaderboard_button.collidepoint(event.pos):
                    show_leaderboard()

                elif settings_button.collidepoint(event.pos):
                    settings_menu()

        pygame.display.flip()
        pygame.time.Clock().tick(30)                

#Show main menu
main_menu()
# Get player username before starting the game
username = get_username()

bcg = background()
pc = player_car()

# Create traffic cars
enemies = pygame.sprite.Group()

for i in range(2):
    enemy = red_car()
    enemy.rect.centerx = LANES[i]
    enemy.rect.centery = -250 * (i + 1)
    enemies.add(enemy)

# Create a coin
my_coin = coin()

# Group for coins
coins = pygame.sprite.Group()
coins.add(my_coin)

# Collected coins counter
coin_score = 0

# Enemy speed settings based on difficulty
if settings["difficulty"] == "easy":
    enemy_speed = 7

elif settings["difficulty"] == "normal":
    enemy_speed = 10

else:
    enemy_speed = 13

next_speed_threshold = 10

cars = pygame.sprite.Group()
cars.add(pc)

# Create road obstacles
obstacles = pygame.sprite.Group()

for i in range(1):
    obstacle = road_obstacle()
    obstacles.add(obstacle)

# Create power-ups group
power_ups = pygame.sprite.Group()

my_power_up = power_up()
power_ups.add(my_power_up)

# Active power-up
active_powerup = None

# Oil slowdown timer
oil_slow_until = 0

# Distance and difficulty
distance = 0
difficulty_level = 1
next_difficulty = 1000

finish_distance = 5000

# Nitro timer
nitro_until = 0

win = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    # Increase distance while playing
    distance += 1

    # Increase difficulty every 1000 distance
    if distance >= next_difficulty:
        difficulty_level += 1
        enemy_speed += 1
        next_difficulty += 1000

        if difficulty_level % 2 == 0 and len(obstacles) < 3:
            new_obstacle = road_obstacle()
            obstacles.add(new_obstacle)

    if distance >= finish_distance:
        running = False
        game_over = True
        win = True    

    bcg.draw()
    bcg.move()

        # Draw and move coins
    for c in coins:
        screen.blit(c.image, c.rect)
        c.move()

    #Draw and move player
    screen.blit(pc.image, pc.rect)
    pc.move()

    #Draw and move traffic cars
    for enemy in enemies:
        screen.blit(enemy.image, enemy.rect)
        enemy.move(enemy_speed, enemies)

    # Draw and move road obstacles
    for obstacle in obstacles:
        screen.blit(obstacle.image, obstacle.rect)
        obstacle.move()    

    # Draw and move power-ups
    for item in power_ups:
        screen.blit(item.image, item.rect)
        item.move()

    # Check if the player collects a coin
    collected_coins = pygame.sprite.spritecollide(pc, coins, False)

    if collected_coins:
        coin_score += my_coin.value

        #Play sound if sound is enabled
        if settings["sound"]:
            coin_sound.play()

        my_coin.respawn()

        if coin_score >= next_speed_threshold:
            enemy_speed += 1
            next_speed_threshold += 10

        # Display enemy score
    font = pygame.font.SysFont("open dyslexic", 18)
    traffic_score = sum(car.score for car in enemies)

    total_score = coin_score * 10 + traffic_score + distance

    text = font.render("Score: " + str(traffic_score), True, (0, 0, 0))
    rect = text.get_rect()
    screen.blit(text, rect)

    # Display collected coins in the top-right corner
    coin_text = font.render("Coins: " + str(coin_score), True, (255, 215, 0))
    coin_rect = coin_text.get_rect()
    coin_rect.topright = (width - 10, 10)
    screen.blit(coin_text, coin_rect)

    #Display distance
    distance_text = font.render(
        "Distance: " + str(distance),
        True, 
        (255, 255, 255)
    )
    screen.blit(distance_text, (10, 35))

    remaining_distance = max(0, finish_distance - distance)

    remaining_text = font.render(
        "Remaining: " + str(remaining_distance),
        True,
        (255, 255, 255)
    )
    screen.blit(remaining_text, (10, 115))
        #Display difficulty level
    level_text = font.render(
        "Level: " + str(difficulty_level),
        True,
        (255, 255, 255)
    )
    screen.blit(level_text, (10, 60))

    #Display active power-up
    if active_powerup == "nitro":
        remaining = max(
            0,
            (nitro_until - pygame.time.get_ticks()) / 1000)

        powerup_text = font.render(
            f"Nitro: {remaining:.1f}s",
            True,
            (0, 150, 255)
        )
        screen.blit(powerup_text, (10, 85))

    #Display Shield
    elif active_powerup == "shield":
        power_text = font.render(
            "SHIELD: ACTIVE",
            True,
            (0, 220, 100)    
    )
        screen.blit(power_text, (10, 85))

    elif active_powerup == "repair":
        power_text = font.render(
            "REPAIR: ACTIVE",
            True,
            (255, 220, 0)
        )
        screen.blit(power_text, (10, 85))    

    #Check collision with traffic 
    crashed = pygame.sprite.spritecollideany(pc, enemies)

    #Check if player collects a power-up
    collected_powerups = pygame.sprite.spritecollide(
        pc, power_ups, False
    )

    if collected_powerups and active_powerup is None:
        active_powerup = my_power_up.kind

        #Actinate Nitro for 4 seconds
        if active_powerup == "nitro":
            nitro_until = pygame.time.get_ticks() + 4000 

        elif active_powerup == "repair":
            if len(obstacles) > 0:
                obstacle = list(obstacles)[0]
                obstacle.respawn() 

            active_powerup = None        

        my_power_up.respawn()


    #Check Nitro duration
    if active_powerup == "nitro":
        if pygame.time.get_ticks() >= nitro_until:
            active_powerup = None
    
    #Check collision with road obstacles
    for obstacle in obstacles:
        if pygame.sprite.collide_rect(pc, obstacle):

            if obstacle.kind == "barrier":
                crashed = True

            elif obstacle.kind == "oil":
                oil_slow_until = pygame.time.get_ticks() + 3000
                obstacle.respawn()
           
    #shield protects the player from one collision
    if crashed and active_powerup == "shield":
        active_powerup = None
        crashed = False

        #Move colliding traffic cars away
        for enemy in enemies:
            if pygame.sprite.collide_rect(pc, enemy):
                enemy.rect.bottom = -100

        #Remove colliding barriers
        for obstacle in obstacles:
            if pygame.sprite.collide_rect(pc, obstacle):
                obstacle.respawn()
    
    #Game over after a crash
    if crashed:                
        screen.fill((125,20,20))

        go_font = pygame.font.SysFont("times new roman",12)

        game_over_text =  go_font.render(
            "Game Over!",
            True, 
            (255,255,255)
        )

        go_rect = game_over_text.get_rect()
        go_rect.center = (width//2,height//2)
        screen.blit(game_over_text,go_rect)

        final_text = go_font.render(
            "Final Score: " + str(total_score),
            True,
            (255, 255, 255)
        )
        final_rect = final_text.get_rect()
        final_rect.center = (width//2, height//2 + 40)
        screen.blit(final_text, final_rect)

        pygame.display.update()
        pygame.time.delay(4000)

        running = False

    pygame.time.Clock().tick(60)

    pygame.display.flip()

# Save player's result
save_score(username, total_score)

# Show victory screen
if win:
    screen.fill((20, 100, 40))

    win_font = pygame.font.SysFont("times new roman", 40)
    win_text = win_font.render(
        "YOU WIN!",
        True,
        (255, 255, 255)
    )

    win_rect = win_text.get_rect()
    win_rect.center = (width // 2, height // 2)
    screen.blit(win_text, win_rect)

    final_font = pygame.font.SysFont("times new roman", 24)
    final_text = final_font.render(f"Final Score: " + str(total_score), True, (255, 255, 255))
    final_rect = final_text.get_rect()
    final_rect.center = (width // 2, height // 2 + 60)
    screen.blit(final_text, final_rect)

    pygame.display.flip()
    pygame.time.delay(4000)

# Show leaderboard after the race
show_leaderboard()    
