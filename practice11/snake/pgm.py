import pygame
import os
import random

from pygame.locals import *

pygame.init()

screen = pygame.display.set_mode((600,400))
# Game settings
WIDTH = 600
HEIGHT = 400
CELL_SIZE = 10

# Score and level
score = 0
level = 1
foods_to_next_level = 3

# Game speed
speed = 8
clock = pygame.time.Clock()
game_over = False


running = True

x = 50
y = 50

fruit_color = (200,120,0)

snake_color = (50,200,50)


segments = [[50,50],[60,50],[70,50],[80,50]]

dir = "r"

fruit = None
eaten = False

image_lib = {}

# Wall position
wall_rect = pygame.Rect(200, 200, 150, 200)

# Generate food at a random position
# Generate food at a random position with a random value
def generate_fruit():
    global fruit_value, fruit_color, fruit_spawn_time

    while True:
        new_fruit = [
            random.randrange(0, WIDTH, CELL_SIZE),
            random.randrange(0, HEIGHT, CELL_SIZE)
        ]

        fruit_rect = pygame.Rect(
            new_fruit[0], new_fruit[1], CELL_SIZE, CELL_SIZE
        )

        # Food must not appear inside the snake or the wall
        if new_fruit not in segments and not fruit_rect.colliderect(wall_rect):

            # Randomly choose food value with different probabilities
            fruit_value = random.choices(
                [1, 2, 3],
                weights=[60, 30, 10]
            )[0]

            # Set color based on food value
            if fruit_value == 1:
                fruit_color = (200, 120, 0)  # Orange
            elif fruit_value == 2:
                fruit_color = (255, 215, 0)  # Gold
            else:
                fruit_color = (255, 0, 255)  # Rare food

            # Save the food creation time
            fruit_spawn_time = pygame.time.get_ticks()

            return new_fruit

fruit = generate_fruit()

# Load images from the folder where this Python file is located
def load_image(path):
    image_path = os.path.join(os.path.dirname(__file__), path)
    loaded_image = pygame.image.load(image_path)
    return loaded_image

pygame.mixer.music.load(
    os.path.join(os.path.dirname(__file__), "open-source-lab-dreamy-times-358804.mp3")
)
pygame.mixer.music.play()

sfx_lib = {}

# Load sound effects and store them in a dictionary
def load_sfx(path):
    sfx = sfx_lib.get(path)

    if sfx is None:
        sound_path = os.path.join(os.path.dirname(__file__), path)
        sfx = pygame.mixer.Sound(sound_path)
        sfx_lib[path] = sfx

    return sfx


while running:

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Control the snake
        if not game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and dir != "d":
                dir = "u"
            elif event.key == pygame.K_DOWN and dir != "u":
                dir = "d"
            elif event.key == pygame.K_LEFT and dir != "r":
                dir = "l"
            elif event.key == pygame.K_RIGHT and dir != "l":
                dir = "r"

    if not game_over:
        # Remove food after 5 seconds if it was not eaten
        current_time = pygame.time.get_ticks()

        if current_time - fruit_spawn_time >= 5000:
            fruit = generate_fruit()

        # Calculate the new head position
        x = segments[-1][0]
        y = segments[-1][1]
        new_head = [x, y]

        if dir == "r":
            new_head[0] += CELL_SIZE
        elif dir == "l":
            new_head[0] -= CELL_SIZE
        elif dir == "u":
            new_head[1] -= CELL_SIZE
        elif dir == "d":
            new_head[1] += CELL_SIZE

        # Check collision with window boundaries
        if (new_head[0] < 0 or new_head[0] >= WIDTH or
                new_head[1] < 0 or new_head[1] >= HEIGHT):
            game_over = True

        # Check collision with the wall
        snake_head_rect = pygame.Rect(
            new_head[0], new_head[1], CELL_SIZE, CELL_SIZE
        )

        if snake_head_rect.colliderect(wall_rect):
            game_over = True

        # Check collision with the snake's body
        if new_head in segments:
            game_over = True

        if not game_over:
            # Add the new head
            segments.append(new_head)

            # Check if the snake eats the fruit
            if new_head == fruit:
                #Add point based on the food value 
                score += fruit_value

                # Increase the level after every 3 fruits
                if score >= level * foods_to_next_level:
                    level += 1
                    speed += 2

                fruit = generate_fruit()
            else:
                # Remove the tail if no food was eaten
                segments.pop(0)

    # Draw the game
    screen.fill((255, 255, 255))
    screen.blit(load_image("wall.png"), (200, 200))

    # Draw the snake
    for segment in segments:
        pygame.draw.rect(
            screen, snake_color,
            pygame.Rect(segment[0], segment[1], 9, 9)
        )

    # Draw the fruit
    pygame.draw.rect(
        screen, fruit_color,
        pygame.Rect(fruit[0], fruit[1], 9, 9)
    )

    # Display score and level
    font = pygame.font.SysFont("times new roman", 20)

    score_text = font.render("Score: " + str(score), True, (0, 0, 0))
    level_text = font.render("Level: " + str(level), True, (0, 0, 0))

    screen.blit(score_text, (10, 10))
    screen.blit(level_text, (480, 10))

    # Display Game Over
    if game_over:
        game_over_font = pygame.font.SysFont("times new roman", 40)
        game_over_text = game_over_font.render(
            "GAME OVER", True, (255, 0, 0)
        )
        screen.blit(game_over_text, (200, 170))

    pygame.display.flip()

    # Control the game speed
    clock.tick(speed)

pygame.quit()