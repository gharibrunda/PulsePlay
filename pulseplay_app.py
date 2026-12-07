# PulsePlay - CSE 111 Checkpoint 3
# Main interactive CLI application

import sqlite3
from pathlib import Path

from basic_operations import (
    search_songs_by_bpm,
    view_user_playlists,
    create_playlist,
    rename_playlist,
)
from recommendations import get_workout_recommendations
from workout_statistics import (
    get_workout_statistics,
    get_heart_rate_statistics,
)
from playlist_operations import (
    add_song_to_playlist,
    remove_song_from_playlist,
)

DATABASE = Path(__file__).with_name("Checkpoint2-dbase.sqlite3")


def display_menu():
    print("\n========== PulsePlay ==========")
    print("1. Search songs by BPM")
    print("2. View user playlists")
    print("3. Create a playlist")
    print("4. Rename a playlist")
    print("5. Workout song recommendations")
    print("6. View workout statistics")
    print("7. Add song to playlist")
    print("8. Remove song from playlist")
    print("9. View workout overview (database view)")
    print("0. Exit")


def get_integer(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("Please enter a valid number.")
        return None


def display_users(conn):
    print("\nAvailable users:")
    rows = conn.execute(
        "SELECT user_id, username FROM Users ORDER BY user_id"
    ).fetchall()

    for row in rows:
        print(f"User {row[0]}: {row[1]}")


def display_sessions(conn, user_id):
    rows = conn.execute(
        """
        SELECT session_id, start_time
        FROM WorkoutSessions
        WHERE user_id = ?
        ORDER BY session_id
        """,
        (user_id,),
    ).fetchall()

    if not rows:
        print("No workout sessions found for this user.")
        return False

    print("\nAvailable workout sessions:")
    for row in rows:
        print(f"Session {row[0]}: {row[1]}")

    return True


def display_playlists(conn, user_id):
    rows = conn.execute(
        """
        SELECT playlist_id, playlist_name
        FROM Playlists
        WHERE user_id = ?
        ORDER BY playlist_id
        """,
        (user_id,),
    ).fetchall()

    print("\nYour playlists:")
    if not rows:
        print("No playlists found.")
        return

    for row in rows:
        print(f"Playlist {row[0]}: {row[1]}")


def display_songs(conn):
    rows = conn.execute(
        """
        SELECT song_id, title, artist, tempo_bpm
        FROM Songs
        ORDER BY song_id
        """
    ).fetchall()

    print("\nAvailable songs:")
    for row in rows:
        print(
            f"Song {row[0]}: {row[1]} - {row[2]} "
            f"({row[3]} BPM)"
        )


def show_recommendations(conn):
    display_users(conn)
    user_id = get_integer("\nEnter user ID: ")
    if user_id is None:
        return

    if not display_sessions(conn, user_id):
        return

    session_id = get_integer("\nEnter workout session ID: ")
    if session_id is None:
        return

    results = get_workout_recommendations(user_id, session_id)

    print("\n========== Workout Song Recommendations ==========")

    if not results:
        print("No recommendations found for this workout.")
        return

    for item in results:
        print(f"\nPhase: {item['phase_name']}")
        print(f"Song: {item['title']} - {item['artist']}")
        print(f"Genre: {item['genre']}")
        print(f"Tempo: {item['tempo_bpm']} BPM")
        print(
            f"Target heart rate: {item['target_hr_min']}-"
            f"{item['target_hr_max']} BPM"
        )
        print(f"Average heart rate: {item['average_heart_rate']}")
        print(f"Recommendation status: {item['status']}")
        if item["user_rating"] is not None:
            print(f"User rating: {item['user_rating']}/5")


def show_workout_statistics(conn):
    display_users(conn)
    user_id = get_integer("\nEnter user ID: ")
    if user_id is None:
        return

    results = get_workout_statistics(user_id)

    print("\n========== Workout Statistics ==========")

    if not results:
        print("No workout statistics found.")
        return

    for item in results:
        print(f"\nWorkout session: {item['session_id']}")
        print(f"Date: {item['start_time']}")
        print(f"Average heart rate: {item['average_heart_rate']}")
        print(
            f"Minimum heart rate: {item['minimum_heart_rate']}"
        )
        print(
            f"Maximum heart rate: {item['maximum_heart_rate']}"
        )
        print(f"Workout phases: {item['phase_count']}")
        print(f"Heart rate readings: {item['reading_count']}")
        print(f"Performance score: {item['performance_score']}")

        if item["comments"]:
            print(f"Comments: {item['comments']}")

    if not display_sessions(conn, user_id):
        return

    session_id = get_integer(
        "\nEnter a session ID to view detailed phase statistics: "
    )
    if session_id is None:
        return

    phase_results = get_heart_rate_statistics(user_id, session_id)

    print("\n========== Heart Rate by Workout Phase ==========")

    for phase in phase_results:
        print(f"\nPhase: {phase['phase_name']}")
        print(f"Average HR: {phase['average_heart_rate']}")
        print(f"Minimum HR: {phase['minimum_heart_rate']}")
        print(f"Maximum HR: {phase['maximum_heart_rate']}")
        print(
            f"Readings in target range: "
            f"{phase['readings_in_target_range']}/{phase['reading_count']}"
        )


def manage_playlist_song(conn, add=True):
    display_users(conn)
    user_id = get_integer("\nEnter user ID: ")
    if user_id is None:
        return

    display_playlists(conn, user_id)

    playlist_id = get_integer("\nEnter playlist ID: ")
    if playlist_id is None:
        return

    display_songs(conn)
    song_id = get_integer("\nEnter song ID: ")
    if song_id is None:
        return

    if add:
        add_song_to_playlist(user_id, playlist_id, song_id)
        print("\nSong successfully added to playlist!")
    else:
        remove_song_from_playlist(user_id, playlist_id, song_id)
        print("\nSong successfully removed from playlist!")


def show_workout_overview(conn):
    rows = conn.execute(
        """
        SELECT
            session_id,
            username,
            start_time,
            target_hr_min,
            target_hr_max,
            average_heart_rate,
            number_of_readings,
            performance_score
        FROM vw_WorkoutOverview
        ORDER BY session_id
        """
    ).fetchall()

    print("\n========== Workout Overview (Database View) ==========")

    if not rows:
        print("No workout sessions found.")
        return

    print("-" * 115)
    print(
        f"{'Session':<9}{'Username':<15}{'Start Time':<22}"
        f"{'Target HR':<14}{'Avg HR':<12}{'Readings':<12}{'Score':<8}"
    )
    print("-" * 115)

    for row in rows:
        target_range = f"{row[3]}-{row[4]}"
        avg_hr = row[5] if row[5] is not None else "N/A"
        score = row[7] if row[7] is not None else "N/A"

        print(
            f"{row[0]:<9}{row[1]:<15}{row[2]:<22}"
            f"{target_range:<14}{str(avg_hr):<12}"
            f"{row[6]:<12}{str(score):<8}"
        )

    print("-" * 115)


def main():
    if not DATABASE.is_file():
        print("Database file not found.")
        return

    conn = sqlite3.connect(DATABASE)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        while True:
            display_menu()
            choice = input("Enter your choice: ").strip()

            try:
                if choice == "1":
                    search_songs_by_bpm(conn)

                elif choice == "2":
                    view_user_playlists(conn)

                elif choice == "3":
                    create_playlist(conn)

                elif choice == "4":
                    rename_playlist(conn)

                elif choice == "5":
                    show_recommendations(conn)

                elif choice == "6":
                    show_workout_statistics(conn)

                elif choice == "7":
                    manage_playlist_song(conn, add=True)

                elif choice == "8":
                    manage_playlist_song(conn, add=False)

                elif choice == "9":
                    show_workout_overview(conn)

                elif choice == "0":
                    print("Thank you for using PulsePlay!")
                    break

                else:
                    print("Invalid choice. Please try again.")

            except ValueError as error:
                print(f"Input error: {error}")

            except sqlite3.Error as error:
                print(f"Database error: {error}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
