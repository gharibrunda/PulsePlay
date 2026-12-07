"""
PulsePlay workout-based song recommendations.

Retrieves recommendations for a user's workout session,
including song details, workout phases, and heart-rate context.
"""

from database import database_session


def get_workout_recommendations(user_id, session_id):
    """
    Retrieve all saved song recommendations for a user's workout.

    Args:
        user_id (int): ID of the workout owner.
        session_id (int): ID of the workout session.

    Returns:
        list[dict]: Recommendations with song, phase, and heart-rate details.

    Raises:
        ValueError: If the workout does not belong to the specified user.
    """

    with database_session() as conn:
        session = conn.execute(
            """
            SELECT session_id
            FROM WorkoutSessions
            WHERE session_id = ? AND user_id = ?
            """,
            (session_id, user_id),
        ).fetchone()

        if session is None:
            raise ValueError(
                "Workout session does not exist or does not belong to this user."
            )

        query = """
            WITH phase_heart_rates AS (
                SELECT
                    phase_id,
                    ROUND(AVG(heart_rate_bpm), 1) AS average_heart_rate,
                    COUNT(*) AS reading_count
                FROM HeartRateReadings
                GROUP BY phase_id
            )
            SELECT
                r.recommendation_id,
                s.song_id,
                s.title,
                s.artist,
                s.genre,
                s.tempo_bpm,
                wp.phase_name,
                w.target_hr_min,
                w.target_hr_max,
                phr.average_heart_rate,
                COALESCE(phr.reading_count, 0) AS reading_count,
                r.status,
                r.user_rating,
                r.recommended_at
            FROM Recommendations AS r
            JOIN Songs AS s
                ON s.song_id = r.song_id
            JOIN WorkoutPhases AS wp
                ON wp.phase_id = r.phase_id
            JOIN WorkoutSessions AS w
                ON w.session_id = wp.session_id
            LEFT JOIN phase_heart_rates AS phr
                ON phr.phase_id = wp.phase_id
            WHERE w.user_id = ?
              AND w.session_id = ?
            ORDER BY wp.start_time, r.recommended_at
        """

        rows = conn.execute(query, (user_id, session_id)).fetchall()

        return [dict(row) for row in rows]
