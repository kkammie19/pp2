import pygame
import json
import os

from game import SnakeGame

from db import get_leaderboard

pygame.init()

WIDTH = 600
HEIGHT = 400

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

# Fonts
title_font = pygame.font.SysFont("times new roman", 50)
font = pygame.font.SysFont("times new roman", 25)
small_font = pygame.font.SysFont("times new roman", 20)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (50, 200, 50)
GRAY = (200, 200, 200)
DARK_GREEN = (30, 140, 30)
BLUE = (30, 144, 255)

SETTINGS_FILE = os.path.join(
    os.path.dirname(__file__),
    "settings.json"
)


def load_settings():
    default_settings = {
        "snake_color": [50, 200, 50],
        "grid": True,
        "sound": True
    }

    try:
        with open(SETTINGS_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return default_settings


def save_settings(settings):
    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)

settings = load_settings()


def show_settings():

    color_options = [
        [50, 200, 50],    # Green
        [255, 0, 0],      # Red
        [30, 144, 255],   # Blue
        [255, 215, 0]     # Yellow
    ]

    color_names = ["Green", "Red", "Blue", "Yellow"]

    color_index = color_options.index(settings["snake_color"])

    while True:
        screen.fill(WHITE)

        title = font.render("SETTINGS", True, GREEN)
        screen.blit(title, (190, 40))

        color_text = small_font.render(
            "Snake color: " + color_names[color_index],
            True,
            BLACK
        )
        screen.blit(color_text, (170, 130))

        grid_text = small_font.render(
            "Grid: " + ("ON" if settings["grid"] else "OFF"),
            True,
            BLACK
        )
        screen.blit(grid_text, (170, 190))

        sound_text = small_font.render(
            "Sound: " + ("ON" if settings["sound"] else "OFF"),
            True,
            BLACK
        )
        screen.blit(sound_text, (170, 250))

        back_button = pygame.Rect(220, 330, 160, 45)
        pygame.draw.rect(screen, GREEN, back_button)

        back_text = small_font.render("BACK", True, WHITE)
        screen.blit(back_text, (270, 340))

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.MOUSEBUTTONDOWN:

                x, y = event.pos

                if 130 <= x <= 470 and 120 <= y <= 165:
                    color_index = (color_index + 1) % len(color_options)
                    settings["snake_color"] = color_options[color_index]

                elif 130 <= x <= 470 and 180 <= y <= 225:
                    settings["grid"] = not settings["grid"]

                elif 130 <= x <= 470 and 240 <= y <= 285:
                    settings["sound"] = not settings["sound"]

                elif back_button.collidepoint(event.pos):
                    save_settings(settings)
                    return

        clock.tick(30)        

def show_leaderboard():

    leaderboard = get_leaderboard()

    screen.fill(WHITE)

    title = title_font.render(
        "LEADERBOARD",
        True,
        GREEN
    )

    screen.blit(title, (160, 20))

    # Table headers
    headers = ["Rank", "Username", "Score", "Level", "Date"]

    positions = [30, 110, 260, 350, 440]

    for i in range(len(headers)):

        text = small_font.render(
            headers[i],
            True,
            BLACK
        )

        screen.blit(text, (positions[i], 100))

    # Display top 10 players
    for index, player in enumerate(leaderboard):

        username, score, level, played_at = player

        values = [
            str(index + 1),
            username,
            str(score),
            str(level),
            played_at.strftime("%d.%m.%Y %H:%M")
        ]

        y = 140 + index * 23

        for i in range(len(values)):

            text = small_font.render(
                values[i],
                True,
                BLACK
            )

            screen.blit(text, (positions[i], y))

    # Back button
    back_button = pygame.Rect(220, 365, 160, 30)

    pygame.draw.rect(screen, GREEN, back_button)

    back_text = small_font.render(
        "BACK",
        True,
        WHITE
    )

    screen.blit(back_text, (270, 370))

    pygame.display.flip()

    return back_button

def show_game_over(score, level):

    screen.fill(WHITE)

    title = title_font.render("GAME OVER", True, (200, 50, 50))
    screen.blit(title, (190, 70))

    score_text = font.render(
        f"Final score: {score}",
        True,
        BLACK
    )
    screen.blit(score_text, (210, 150))

    level_text = font.render(
        f"Level reached: {level}",
        True,
        BLACK
    )
    screen.blit(level_text, (210, 190))

    retry_button = pygame.Rect(200, 250, 200, 40)
    menu_button = pygame.Rect(200, 305, 200, 40)

    pygame.draw.rect(screen, GREEN, retry_button)
    pygame.draw.rect(screen, BLUE, menu_button)

    retry_text = font.render("RETRY", True, WHITE)
    menu_text = font.render("MAIN MENU", True, WHITE)

    screen.blit(retry_text, (260, 255))
    screen.blit(menu_text, (230, 310))

    pygame.display.flip()

    return retry_button, menu_button

def start_game(username):

    game = SnakeGame(username, settings)
    score, level = game.run()

    print("GAME RUN FINISHED")
    print("Score:", score, "Level:", level)

    return score, level


def show_main_menu():

    username = ""

    play_button = pygame.Rect(200, 210, 200, 40)
    leaderboard_button = pygame.Rect(200, 255, 200, 40)
    settings_button = pygame.Rect(200, 300, 200, 40)
    quit_button = pygame.Rect(200, 345, 200, 40)

    menu_running = True

    while menu_running:

        screen.fill(WHITE)

        title = title_font.render("SNAKE GAME", True, GREEN)
        screen.blit(title, (155, 70))

        name_text = font.render("Enter your username:", True, BLACK)
        screen.blit(name_text, (180, 145))

        input_rect = pygame.Rect(150, 180, 300, 30)
        pygame.draw.rect(screen, GRAY, input_rect, 2)

        username_text = small_font.render(username, True, BLACK)
        screen.blit(username_text, (160, 185))

        pygame.draw.rect(screen, GREEN, play_button)
        play_text = font.render("PLAY", True, WHITE)
        screen.blit(play_text, (265, 215))

        pygame.draw.rect(screen, BLUE, leaderboard_button)
        leaderboard_text = font.render("Leaderboard", True, WHITE)
        screen.blit(leaderboard_text, (215, 270))

        pygame.draw.rect(screen, BLUE, settings_button)
        settings_text = font.render("Settings", True, WHITE)
        screen.blit(settings_text, (250, 300))

        pygame.draw.rect(screen, (200, 50, 50), quit_button)
        quit_text = font.render("QUIT", True, WHITE)
        screen.blit(quit_text, (265, 325))

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_RETURN:
                    if username.strip():
                        return username.strip()

                elif event.unicode.isprintable() and len(username) < 50:
                    username += event.unicode

            if event.type == pygame.MOUSEBUTTONDOWN:

                if play_button.collidepoint(event.pos):
                    if username.strip():
                        return username.strip()

                elif leaderboard_button.collidepoint(event.pos):
                    back_button = show_leaderboard()
                    waiting = True

                    while waiting:
                        for menu_event in pygame.event.get():

                            if menu_event.type == pygame.QUIT:
                                return None

                            elif menu_event.type == pygame.MOUSEBUTTONDOWN:
                                if back_button.collidepoint(menu_event.pos):
                                    waiting = False

                        clock.tick(60)

                elif settings_button.collidepoint(event.pos):
                    show_settings()

                elif quit_button.collidepoint(event.pos):
                    return None

        clock.tick(60)

    return None


# Main application loop
running = True

while running:

    username = show_main_menu()

    if username is None:
        break

    play_again = True

    while play_again:

        score, level = start_game(username)

        retry_button, menu_button = show_game_over(score, level)

        waiting = True

        while waiting:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    waiting = False
                    play_again = False
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:

                    if retry_button.collidepoint(event.pos):
                        waiting = False

                    elif menu_button.collidepoint(event.pos):
                        waiting = False
                        play_again = False

            clock.tick(60)

pygame.quit()
