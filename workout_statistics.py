
"""
PulsePlay workout and heart-rate statistics.

Provides workout-level summaries and heart-rate statistics
for individual workout phases.
"""

from database import database_session


def get_workout_statistics(user_id):
    """
    Retrieve workout summaries for a user.

    Returns:
        list[dict]: Workout dates, heart-rate summaries, phase counts,
                    reading counts, and performance ratings.
    """

    query = """
        SELECT
            w.session_id,
            w.start_time,
            w.end_time,
            w.target_hr_min,
            w.target_hr_max,
            COUNT(DISTINCT wp.phase_id) AS phase_count,
            COUNT(hr.reading_id) AS reading_count,
            ROUND(AVG(hr.heart_rate_bpm), 1) AS average_heart_rate,
            MIN(hr.heart_rate_bpm) AS minimum_heart_rate,
            MAX(hr.heart_rate_bpm) AS maximum_heart_rate,
            pr.performance_score,
            pr.comments
        FROM WorkoutSessions AS w
        LEFT JOIN WorkoutPhases AS wp
            ON wp.session_id = w.session_id
        LEFT JOIN HeartRateReadings AS hr
            ON hr.phase_id = wp.phase_id
        LEFT JOIN PerformanceRatings AS pr
            ON pr.session_id = w.session_id
        WHERE w.user_id = ?
        GROUP BY w.session_id
        ORDER BY w.start_time, w.session_id
    """

    with database_session() as conn:
        rows = conn.execute(query, (user_id,)).fetchall()
        return [dict(row) for row in rows]


def get_heart_rate_statistics(user_id, session_id):
    """
    Retrieve heart-rate statistics for each phase in a workout.

    Raises:
        ValueError: If the workout does not exist or belong to the user.

    Returns:
        list[dict]: Per-phase average, minimum, maximum, and target-range counts.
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
            SELECT
                wp.phase_id,
                wp.phase_name,
                wp.start_time,
                wp.end_time,
                w.target_hr_min,
                w.target_hr_max,
                COUNT(hr.reading_id) AS reading_count,
                ROUND(AVG(hr.heart_rate_bpm), 1) AS average_heart_rate,
                MIN(hr.heart_rate_bpm) AS minimum_heart_rate,
                MAX(hr.heart_rate_bpm) AS maximum_heart_rate,
                COALESCE(
                    SUM(
                        CASE
                            WHEN hr.heart_rate_bpm
                                BETWEEN w.target_hr_min AND w.target_hr_max
                            THEN 1
                            ELSE 0
                        END
                    ),
                    0
                ) AS readings_in_target_range
            FROM WorkoutPhases AS wp
            JOIN WorkoutSessions AS w
                ON w.session_id = wp.session_id
            LEFT JOIN HeartRateReadings AS hr
                ON hr.phase_id = wp.phase_id
            WHERE w.user_id = ?
              AND w.session_id = ?
            GROUP BY wp.phase_id
            ORDER BY wp.start_time, wp.phase_id
        """

        rows = conn.execute(query, (user_id, session_id)).fetchall()
        return [dict(row) for row in rows]
