import psycopg2

from config import (
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
    DB_HOST,
    DB_PORT
)


# Connect to PostgreSQL
def connect_db():

    connection = psycopg2.connect(
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

    return connection


# Find player or create a new one
def get_or_create_player(username):

    username = username.strip()

    connection = connect_db()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO players (username)
                VALUES (%s)
                ON CONFLICT (username)
                DO UPDATE SET username = EXCLUDED.username
                RETURNING id;
                """,
                (username,)
            )

            player_id = cursor.fetchone()[0]

        connection.commit()

        return player_id

    finally:
        connection.close()


# Save game result
def save_game_result(username, score, level):

    player_id = get_or_create_player(username)

    connection = connect_db()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO game_sessions
                (player_id, score, level_reached)
                VALUES (%s, %s, %s);
                """,
                (player_id, score, level)
            )

        connection.commit()

    finally:
        connection.close()


# Get player's personal best
def get_personal_best(username):

    connection = connect_db()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT MAX(gs.score)
                FROM game_sessions gs
                JOIN players p ON gs.player_id = p.id
                WHERE p.username = %s;
                """,
                (username,)
            )

            result = cursor.fetchone()[0]

            return result if result is not None else 0

    finally:
        connection.close()


# Get Top 10 leaderboard
def get_leaderboard():

    connection = connect_db()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    p.username,
                    gs.score,
                    gs.level_reached,
                    gs.played_at
                FROM game_sessions gs
                JOIN players p ON gs.player_id = p.id
                ORDER BY gs.score DESC, gs.played_at ASC
                LIMIT 10;
                """
            )

            results = cursor.fetchall()

            return results

    finally:
        connection.close()
