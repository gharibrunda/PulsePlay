"""
PulsePlay playlist operations.

Allows users to add songs to and remove songs from
their own playlists.
"""

from database import database_session


def add_song_to_playlist(user_id, playlist_id, song_id):
    """
    Add a song to a playlist owned by the specified user.

    Raises:
        ValueError: If the playlist or song does not exist,
                    the playlist belongs to another user,
                    or the song is already in the playlist.
    """

    with database_session() as conn:
        playlist = conn.execute(
            """
            SELECT playlist_id
            FROM Playlists
            WHERE playlist_id = ? AND user_id = ?
            """,
            (playlist_id, user_id),
        ).fetchone()

        if playlist is None:
            raise ValueError(
                "Playlist does not exist or does not belong to this user."
            )

        song = conn.execute(
            "SELECT song_id FROM Songs WHERE song_id = ?",
            (song_id,),
        ).fetchone()

        if song is None:
            raise ValueError("Song does not exist.")

        existing = conn.execute(
            """
            SELECT 1
            FROM PlaylistSongs
            WHERE playlist_id = ? AND song_id = ?
            """,
            (playlist_id, song_id),
        ).fetchone()

        if existing is not None:
            raise ValueError("Song is already in this playlist.")

        conn.execute(
            """
            INSERT INTO PlaylistSongs (playlist_id, song_id)
            VALUES (?, ?)
            """,
            (playlist_id, song_id),
        )

        return True


def remove_song_from_playlist(user_id, playlist_id, song_id):
    """
    Remove a song from a playlist owned by the specified user.

    Raises:
        ValueError: If the playlist does not belong to the user
                    or the song is not in the playlist.
    """

    with database_session() as conn:
        playlist = conn.execute(
            """
            SELECT playlist_id
            FROM Playlists
            WHERE playlist_id = ? AND user_id = ?
            """,
            (playlist_id, user_id),
        ).fetchone()

        if playlist is None:
            raise ValueError(
                "Playlist does not exist or does not belong to this user."
            )

        result = conn.execute(
            """
            DELETE FROM PlaylistSongs
            WHERE playlist_id = ? AND song_id = ?
            """,
            (playlist_id, song_id),
        )

        if result.rowcount == 0:
            raise ValueError("Song is not in this playlist.")

        return True
