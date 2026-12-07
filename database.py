"""
PulsePlay database connection and transaction management.

Provides reusable SQLite connections with foreign-key enforcement,
row-based query results, and safe transaction handling.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "Checkpoint2-dbase.sqlite3"


def get_connection():
    """
    Open a connection to the PulsePlay SQLite database.

    Returns:
        sqlite3.Connection: An open database connection.
    """
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def transaction(connection):
    """
    Execute a group of database operations as one transaction.

    Commits all changes if successful.
    Rolls back all changes if an error occurs.
    """
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise


@contextmanager
def database_session():
    """
    Open a database connection and manage its transaction.

    Automatically commits on success, rolls back on failure,
    and closes the connection when finished.
    """
    connection = get_connection()

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
