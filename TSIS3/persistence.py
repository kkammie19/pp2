import json
import os

BASE_DIR = os.path.dirname(__file__)
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.json")


def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        return []

    with open(LEADERBOARD_FILE, "r") as file:
        return json.load(file)


def save_score(username, score):
    leaderboard = load_leaderboard()

    leaderboard.append({
        "username": username,
        "score": score
    })

    leaderboard.sort(
        key=lambda player: player["score"],
        reverse=True
    )

    leaderboard = leaderboard[:10]

    with open(LEADERBOARD_FILE, "w") as file:
        json.dump(leaderboard, file, indent=4)

# Default game settings
DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "red",
    "difficulty": "normal"
}


# Load game settings
def load_settings():
    if not os.path.exists(os.path.join(BASE_DIR, "settings.json")):
        return DEFAULT_SETTINGS.copy()

    with open(os.path.join(BASE_DIR, "settings.json"), "r") as file:
        return json.load(file)


# Save game settings
def save_settings(settings):
    settings_file = os.path.join(BASE_DIR, "settings.json")

    with open(settings_file, "w") as file:
        json.dump(settings, file, indent=4)
