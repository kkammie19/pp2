import pygame
from pygame.locals import *
import random
import os

pygame.init()

width = 300
height = 600
"""surface"""
screen = pygame.display.set_mode((width,height))

running = True


class player_car(pygame.sprite.Sprite):
    def __init__(self,path = "player_car.png"):
        super().__init__()
        imported_image = pygame.image.load(os.path.join(os.path.dirname(__file__), path))
        self.image = pygame.transform.scale(imported_image,(width//4,height//4))
        self.rect = self.image.get_rect()
        self.rect.center = (47,525)
    
    def move(self):
        button = pygame.key.get_pressed()

        if button[K_a]:
            self.rect.centerx -= 5
        elif button[K_d]:
            self.rect.centerx += 5

        #boundaries:
        if self.rect.centerx < 47:
            self.rect.centerx = 47
        if self.rect.centerx > 253:
            self.rect.centerx = 253

class red_car(pygame.sprite.Sprite):
    def __init__(self, path = "enemy_car.png"):
        super().__init__()
        image_path = os.path.join(os.path.dirname(__file__), path)
        self.image = pygame.transform.scale(pygame.image.load(image_path), (width//4, height//4))
        self.rect = self.image.get_rect()
        self.rect.centerx = random.randint(47,253)
        self.score = 0

    def move(self, speed = 10):
        self.rect.centery += speed

        if self.rect.centery > 675:
            self.rect.centery = -75
            self.rect.centerx = random.randint(47,253)
            self.score += 10

class background:
    def __init__(self, path = "road.png"):
        imported_image = pygame.image.load(os.path.join(os.path.dirname(__file__), path))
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

    # Create a coin with a random value and color
    def create_coin(self):
        self.image.fill((0, 0, 0, 0))

        # Randomly choose the coin value
        self.value = random.choices(
            [1, 3, 5],
            weights=[60, 30, 10]
        )[0]

        # Draw coin based on its value
        if self.value == 1:
            color = (180, 120, 50)  # Bronze
        elif self.value == 3:
            color = (255, 215, 0)  # Gold
        else:
            color = (255, 0, 255)  # Rare

        pygame.draw.circle(self.image, color, (12, 12), 11)
        pygame.draw.circle(self.image, (255, 255, 150), (12, 12), 7)

    # Place coin at a random position on the road
    def respawn(self):
        self.create_coin()
        self.rect.centerx = random.randint(47, 253)
        self.rect.centery = random.randint(-600, -50)

    # Move coin down with the road
    def move(self):
        self.rect.centery += 3

        # Respawn when coin leaves the screen
        if self.rect.top > height:
            self.respawn()

bcg = background()
pc = player_car()
enemy = red_car()

# Create a coin
my_coin = coin()

# Group for coins
coins = pygame.sprite.Group()
coins.add(my_coin)

# Collected coins counter
coin_score = 0

# Enemy speed settings
enemy_speed = 10
next_speed_threshold = 10

cars = pygame.sprite.Group()
cars.add(pc)
cars.add(enemy)

enemies = pygame.sprite.Group()
enemies.add(enemy)


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    bcg.draw()
    bcg.move()

        # Draw and move coins
    for c in coins:
        screen.blit(c.image, c.rect)
        c.move()

    for car in cars:
        screen.blit(car.image,car.rect)

        if car == enemy:
            car.move(enemy_speed)
        else:    
            car.move()

    # Check if the player collects a coin
    collected_coins = pygame.sprite.spritecollide(pc, coins, False)

    if collected_coins:
        coin_score += my_coin.value
        my_coin.respawn()

        if coin_score >= next_speed_threshold:
            enemy_speed += 1
            next_speed_threshold += 10

        # Display enemy score
    font = pygame.font.SysFont("open dyslexic", 18)
    text = font.render("Score: " + str(enemy.score), True, (0, 0, 0))
    rect = text.get_rect()
    screen.blit(text, rect)

    # Display collected coins in the top-right corner
    coin_text = font.render("Coins: " + str(coin_score), True, (255, 215, 0))
    coin_rect = coin_text.get_rect()
    coin_rect.topright = (width - 10, 10)
    screen.blit(coin_text, coin_rect)

    if pygame.sprite.spritecollideany(pc,enemies):
        screen.fill((125,20,20))

        go_font = pygame.font.SysFont("times new roman",12)

        game_over_text =  go_font.render("Game Over! Your final score is: "+str(enemy.score),True, (20,200,200))
        go_rect = game_over_text.get_rect()
        go_rect.center = (width//2,height//2)
        screen.blit(game_over_text,go_rect)
        pygame.display.update()
        pygame.time.delay(4000)

        running = False




    pygame.time.Clock().tick(60)

    pygame.display.flip()
