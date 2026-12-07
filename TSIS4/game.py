import pygame
import random
import os

from config import *


class SnakeGame:

    def __init__(self, username, settings):
        pygame.init()

        from db import get_or_create_player, get_personal_best

        self.username = username.strip()
        self.settings = settings 

        get_or_create_player(self.username)

        self.personal_best = get_personal_best(self.username)
        self.result_saved = False 

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()

        # Score and level
        self.score = 0
        self.level = 1
        self.speed = INITIAL_SPEED

        # Snake
        self.segments = [
            [50, 50],
            [60, 50],
            [70, 50],
            [80, 50]
        ]

        self.direction = "r"
        self.game_over = False
        self.running = True

        # Snake and food colors
        self.snake_color = tuple(self.settings["snake_color"])
        self.fruit_color = RED

        # Wall
        self.wall_rect = pygame.Rect(200, 200, 150, 200)

        # Dynamic obstacles
        self.obstacles = []
        
        # Load wall image once
        self.wall_image = None
        wall_path = os.path.join(
            os.path.dirname(__file__),
            "assets",
            "wall.png"
        )

        if os.path.exists(wall_path):
            self.wall_image = pygame.image.load(wall_path)

        # Background music
        music_path = os.path.join(
            os.path.dirname(__file__),
            "assets",
            "open-source-lab-dreamy-times-358804.mp3"
        )

        if self.settings["sound"] and os.path.exists(music_path):
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass

        # Food
        self.fruit_value = 1
        self.fruit = None
        self.fruit_spawn_time = 0

        self.fruit = self.generate_fruit()

        # Power-ups
        self.powerup = None
        self.powerup_type = None
        self.powerup_spawn_time = 0

        self.active_powerup = None
        self.powerup_end_time = 0
        self.powerup_original_speed = None

        # Shield
        self.has_shield = False

        # Font
        self.font = pygame.font.SysFont("times new roman", 20)

    # Generate food
    def generate_fruit(self):

        while True:

            new_fruit = [
                random.randrange(0, WIDTH, CELL_SIZE),
                random.randrange(0, HEIGHT, CELL_SIZE)
            ]

            fruit_rect = pygame.Rect(
                new_fruit[0],
                new_fruit[1],
                CELL_SIZE,
                CELL_SIZE
            )

            # Food must not appear inside snake or wall
            if (
                new_fruit not in self.segments
                and not fruit_rect.colliderect(self.wall_rect)
            ):

                #Check if food is poisonous
                self.is_poison = random.randint(1, 100) <= POISON_CHANCE

                if self.is_poison:
                    self.fruit_color = POISON_COLOR
                    self.fruit_value = 0 

                else:
                    self.fruit_value = random.choices(
                        [1, 2, 3],
                        weights = [60, 30, 10]
                    )[0]    

                if self.fruit_value == 1:
                    self.fruit_color = RED

                elif self.fruit_value == 2:
                    self.fruit_color = BLUE

                else:
                    self.fruit_color = PURPLE

                self.fruit_spawn_time = pygame.time.get_ticks()

                return new_fruit

    #Generate power-up
    def generate_powerup(self):

        if self.powerup is not None:
            return
        if random.randint(1, 100) <= POWERUP_CHANCE:
            while True:
                new_powerup = [
                random.randrange(0, WIDTH, CELL_SIZE),
                random.randrange(0, HEIGHT, CELL_SIZE)
                ]

                powerup_rect = pygame.Rect(
                new_powerup[0],
                new_powerup[1],
                CELL_SIZE,
                CELL_SIZE
                )

                if (
                   new_powerup not in self.segments
                   and new_powerup != self.fruit
                   and not powerup_rect.colliderect(self.wall_rect)
                ):
                    self.powerup = new_powerup

                    self.powerup_type = random.choice([
                        "speed",
                        "slow",
                        "shield"
                    ])
                    self.powerup_spawn_time = pygame.time.get_ticks()
                    return 

    # Generate dynamic obstacles
    def generate_obstacles(self):

        self.obstacles = []

        if self.level < OBSTACLE_START_LEVEL:
            return

        attempts = 0

        while len(self.obstacles) < OBSTACLE_COUNT and attempts < 100:
            attempts += 1

            x = random.randrange(0, WIDTH, CELL_SIZE)
            y = random.randrange(0, HEIGHT, CELL_SIZE)

            obstacle = pygame.Rect(
                x,
                y,
                CELL_SIZE,
                CELL_SIZE
            )

            # Do not place obstacles on the snake
            if [x, y] in self.segments:
                continue

            # Do not place obstacles on the fruit
            if self.fruit == (x, y):
                continue

            # Do not place obstacles on power-ups
            if self.powerup == (x, y):
                continue

            # Do not place obstacles near the starting snake
            if obstacle.colliderect(pygame.Rect(40, 40, 60, 30)):
                continue

            # Do not overlap the wall
            if obstacle.colliderect(self.wall_rect):
                continue

            # Do not overlap existing obstacles
            if any(obstacle.colliderect(item) for item in self.obstacles):
                continue

            self.obstacles.append(obstacle)             

    # Update power-ups
    def update_powerup(self):

        current_time = pygame.time.get_ticks()

        # Generate a new power-up
        if self.powerup is None:
            self.generate_powerup()

        # Remove power-up after 8 seconds
        if (
            self.powerup is not None
            and current_time - self.powerup_spawn_time >= POWERUP_SPAWN_DURATION
        ):
            self.powerup = None
            self.powerup_type = None

        # End active power-up after 5 seconds
        if (
            self.active_powerup is not None
            and current_time >= self.powerup_end_time
        ):
            if self.active_powerup == "shield":
                self.has_shiels = False 

            self.active_powerup = None

        if self.active_powerup is None and self.powerup_original_speed is not None:
            self.speed = self.powerup_original_speed
            self.powerup_original_speed = None

    # Activate power-up
    def activate_powerup(self):

        self.active_powerup = self.powerup_type
        self.powerup_end_time = (
            pygame.time.get_ticks() + POWERUP_DURATION
        )

        self.powerup_original_speed = self.speed

        if self.powerup_type == "speed":
            self.speed += SPEED_BOOST

        elif self.powerup_type == "slow":
            self.speed = max(1, self.speed - SLOW_MOTION)

        elif self.powerup_type == "shield":
            self.has_shield = True

        self.powerup = None
        self.powerup_type = None           

    # Handle keyboard events
    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False

            if (
                not self.game_over
                and event.type == pygame.KEYDOWN
            ):

                if event.key == pygame.K_UP and self.direction != "d":
                    self.direction = "u"

                elif event.key == pygame.K_DOWN and self.direction != "u":
                    self.direction = "d"

                elif event.key == pygame.K_LEFT and self.direction != "r":
                    self.direction = "l"

                elif event.key == pygame.K_RIGHT and self.direction != "l":
                    self.direction = "r"

    # Move snake
    def move_snake(self):

        x = self.segments[-1][0]
        y = self.segments[-1][1]

        new_head = [x, y]

        if self.direction == "r":
            new_head[0] += CELL_SIZE

        elif self.direction == "l":
            new_head[0] -= CELL_SIZE

        elif self.direction == "u":
            new_head[1] -= CELL_SIZE

        elif self.direction == "d":
            new_head[1] += CELL_SIZE

        # Check if snake collects a power-up
        if self.powerup is not None and new_head == self.powerup:
            self.activate_powerup()    

        # Check window boundaries
        if (
            new_head[0] < 0
            or new_head[0] >= WIDTH
            or new_head[1] < 0
            or new_head[1] >= HEIGHT
        ):
            self.game_over = True
            return

        snake_head_rect = pygame.Rect(
            new_head[0],
            new_head[1],
            CELL_SIZE,
            CELL_SIZE
        )

        # Check wall collision
        if snake_head_rect.colliderect(self.wall_rect):

            if self.has_shield:
                self.has_shield = False
                self.active_powerup = None

            else:    
                self.game_over = True
                return

        # Check collision with dynamic obstacles
        for obstacle in self.obstacles:
            if snake_head_rect.colliderect(obstacle):

                if self.has_shield:
                    self.has_shield = False
                    self.active_powerup = None

                else:
                    self.game_over = True
                    return    

        # Check collision with snake body
        if new_head in self.segments:

            if self.has_shield:
                self.has_shield = False
                self.active_powerup = None

            else:
                self.game_over = True
                return

        self.segments.append(new_head)

        # Check if snake eats food
        if new_head == self.fruit:

            if self.is_poison:
                #Remove 2 segments
                for _ in range(2):
                    if self.segments:
                        self.segments.pop(0)

                #Game over if snake is too short 
                if len(self.segments) <= 1:
                    self.game_over = True

            else:
                self.score += self.fruit_value                    

                # Increase level
                if self.score >= self.level * FOODS_TO_NEXT_LEVEL:
                    self.level += 1
                    self.speed += SPEED_INCREASE
                    self.generate_obstacles()
                    print("Level:", self.level, "Obstacles:", len(self.obstacles))

            self.fruit = self.generate_fruit()

        else:
            self.segments.pop(0)

    # Update food timer
    def update_food(self):

        current_time = pygame.time.get_ticks()

        if current_time - self.fruit_spawn_time >= FOOD_DURATION:
            self.fruit = self.generate_fruit()

    # Draw everything
    def draw(self):

        self.screen.fill(WHITE)

        #Draw grid
        if self.settings["grid"]:
            for x in range(0, WIDTH, CELL_SIZE):
                pygame.draw.line(
                    self.screen,
                    GRAY,
                    (x, 0),
                    (x, HEIGHT)
                )

            for y in range(0, HEIGHT, CELL_SIZE):
                pygame.draw.line(
                    self.screen,
                    GRAY,
                    (0, y),
                    (WIDTH, y)
                )    

        # Draw wall
        if self.wall_image:
            self.screen.blit(self.wall_image, (200, 200))
        else:
            pygame.draw.rect(
                self.screen,
                GRAY,
                self.wall_rect
            )

        # Draw dynamic obstacles
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, OBSTACLE_COLOR, obstacle)    

        # Draw snake
        for segment in self.segments:

            pygame.draw.rect(
                self.screen,
                self.snake_color,
                pygame.Rect(
                    segment[0],
                    segment[1],
                    9,
                    9
                )
            )

        # Draw food
        pygame.draw.rect(
            self.screen,
            self.fruit_color,
            pygame.Rect(
                self.fruit[0],
                self.fruit[1],
                9,
                9
            )
        )

        #Draw power-up
        if self.powerup is not None:
            if self.powerup_type == "speed":
                powerup_color = SPEED_BOOST_COLOR

            elif self.powerup_type == "slow":
                powerup_color = SLOW_MOTION_COLOR

            else:
                powerup_color = SHIELD_COLOR

            pygame.draw.rect(
                self.screen,
                powerup_color,
                pygame.Rect(
                    self.powerup[0],
                    self.powerup[1],
                    CELL_SIZE,
                    CELL_SIZE
                ) 
            )       

        # Display score
        score_text = self.font.render(
            "Score: " + str(self.score),
            True,
            BLACK
        )

        # Display level
        level_text = self.font.render(
            "Level: " + str(self.level),
            True,
            BLACK
        )

        self.screen.blit(score_text, (10, 10))
        self.screen.blit(level_text, (480, 10))

        best_text = self.font.render(
            "Personal Best: " + str(self.personal_best),
            True,
            BLACK
        )

        self.screen.blit(best_text, (200, 10))

        # Game over message
        if self.game_over:

            game_over_font = pygame.font.SysFont(
                "times new roman",
                40
            )

            game_over_text = game_over_font.render(
                "GAME OVER",
                True,
                RED
            )

            self.screen.blit(
                game_over_text,
                (200, 170)
            )

        pygame.display.flip()

    # Start game
    def run(self):

        while self.running:

            self.handle_events()

            if not self.game_over:

                self.update_food()
                self.update_powerup()
                self.move_snake()

                #Save result once after Game Over
                if self.game_over and not self.result_saved:
                    from db import save_game_result

                    save_game_result(
                        self.username,
                        self.score,
                        self.level
                    )

                    self.result_saved = True

                    self.personal_best = max(
                        self.personal_best,
                        self.score
                    )

            self.draw()

            if self.game_over:
                break

            self.clock.tick(self.speed)

        pygame.mixer.music.stop()

        return self.score, self.level
