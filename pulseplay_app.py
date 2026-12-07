# PulsePlay - CSE 111 Checkpoint 3
# Main CLI structure

import sqlite3
from basic_operations import search_songs_by_bpm, view_user_playlists, create_playlist, rename_playlist
from pathlib import Path

DATABASE = Path(__file__).with_name("Checkpoint2-dbase.sqlite3")


# Display the main menu
def display_menu():
    teal = "\033[96m"
    bold = "\033[1m"
    reset = "\033[0m"
    gray = "\033[90m"

    print()
    print(teal + "=" * 48 + reset)
    print(teal + bold + "              P U L S E P L A Y" + reset)
    print(gray + "          Your workout. Your rhythm." + reset)
    print(teal + "=" * 48 + reset)

    print(teal + "\n  MUSIC DISCOVERY" + reset)
    print("  [1] Search songs by BPM")

    print(teal + "\n  MY PLAYLISTS" + reset)
    print("  [2] View user playlists")
    print("  [3] Create a playlist")
    print("  [4] Rename a playlist")
    print("  [7] Add song to playlist")
    print("  [8] Remove song from playlist")

    print(teal + "\n  WORKOUT INSIGHTS" + reset)
    print("  [5] Workout song recommendations")
    print("  [6] View workout statistics")

    print(gray + "\n  [0] Exit PulsePlay" + reset)
    print(teal + "-" * 48 + reset)


# Handle user selections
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

            if choice == "1":
                search_songs_by_bpm(conn)

            elif choice == "2":
                view_user_playlists(conn)

            elif choice == "3":
                create_playlist(conn)

            elif choice == "4":
                rename_playlist(conn)

            elif choice == "5":
                print("Workout song recommendations")

            elif choice == "6":
                print("View workout statistics")

            elif choice == "7":
                print("Add song to playlist")

            elif choice == "8":
                print("Remove song from playlist")

            elif choice == "0":
                print("Thank you for using PulsePlay!")
                break

            else:
                print("\033[91mInvalid choice. Please try again.\033[0m")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
