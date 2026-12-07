# PulsePlay - Checkpoint 3
# Basic database operations
# Author: Roma Alimchandani


# Option 1: Search songs by BPM range
def search_songs_by_bpm(conn):
    try:
        min_bpm = int(input("Enter minimum BPM: "))
        max_bpm = int(input("Enter maximum BPM: "))

        if min_bpm <= 0 or max_bpm < min_bpm:
            print("\033[91mInvalid BPM range.\033[0m")
            return

        query = """
            SELECT song_id, title, artist, tempo_bpm
            FROM Songs
            WHERE tempo_bpm BETWEEN ? AND ?
            ORDER BY tempo_bpm DESC
        """

        rows = conn.execute(query, (min_bpm, max_bpm)).fetchall()

        if not rows:
            print("\033[91mNo songs found in this BPM range.\033[0m")
            return

        print("\n\033[96mMATCHING SONGS\033[0m")
        print("-" * 72)
        print(f"{'ID':<5}{'Song':<28}{'Artist':<25}{'BPM':>8}")
        print("-" * 72)

        for row in rows:
            print(f"{row[0]:<5}{row[1]:<28}{row[2]:<25}{row[3]:>8}")

        print("-" * 72)
        print(f"\033[92m{len(rows)} matching songs found.\033[0m")

    except ValueError:
        print("\033[91mPlease enter valid numbers.\033[0m")


# Option 2: View playlists belonging to a user
def view_user_playlists(conn):
    try:
        user_id = int(input("Enter user ID: "))

        query = """
            SELECT playlist_id, playlist_name, created_at
            FROM Playlists
            WHERE user_id = ?
            ORDER BY playlist_id
        """

        rows = conn.execute(query, (user_id,)).fetchall()

        if not rows:
            print("\033[91mNo playlists found for this user.\033[0m")
            return

        print("\n\033[96mUSER PLAYLISTS\033[0m")
        print("-" * 65)
        print(f"{'ID':<6}{'Playlist Name':<32}{'Created At':<22}")
        print("-" * 65)

        for row in rows:
            print(f"{row[0]:<6}{row[1]:<32}{row[2]:<22}")

        print("-" * 65)
        print(f"\033[92m{len(rows)} playlists found.\033[0m")

    except ValueError:
        print("\033[91mPlease enter a valid user ID.\033[0m")


# Option 3: Create a new playlist
def create_playlist(conn):
    import sqlite3

    try:
        user_id = int(input("Enter user ID: "))
        playlist_name = input("Enter playlist name: ").strip()

        if not playlist_name:
            print("\033[91mPlaylist name cannot be empty.\033[0m")
            return

        user = conn.execute(
            "SELECT user_id FROM Users WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            print("\033[91mUser does not exist.\033[0m")
            return

        query = """
            INSERT INTO Playlists (user_id, playlist_name, created_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """

        cursor = conn.execute(query, (user_id, playlist_name))
        conn.commit()

        print("\033[92mPlaylist created successfully!\033[0m")
        print(f"New playlist ID: {cursor.lastrowid}")

    except ValueError:
        print("\033[91mPlease enter a valid user ID.\033[0m")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"\033[91mDatabase error: {error}\033[0m")


# Option 4: Rename an existing playlist
def rename_playlist(conn):
    import sqlite3

    try:
        playlist_id = int(input("Enter playlist ID: "))
        new_name = input("Enter new playlist name: ").strip()

        if not new_name:
            print("\033[91mPlaylist name cannot be empty.\033[0m")
            return

        query = """
            UPDATE Playlists
            SET playlist_name = ?
            WHERE playlist_id = ?
        """

        cursor = conn.execute(query, (new_name, playlist_id))

        if cursor.rowcount == 0:
            conn.rollback()
            print("\033[91mPlaylist does not exist.\033[0m")
            return

        conn.commit()
        print("\033[92mPlaylist renamed successfully!\033[0m")

    except ValueError:
        print("\033[91mPlease enter a valid playlist ID.\033[0m")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"\033[91mDatabase error: {error}\033[0m")
