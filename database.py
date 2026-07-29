import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("campus_agent.db")


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_database():
    connection= get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOY NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    connection.close()

def save_message(session_id,role,content):
    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO messages(session_id,role,content)
            VALUES(?,?,?)
        """,
        (session_id,role,content),
    )

    connection.commit()
    message_id = cursor.lastrowid
    connection.close()

    return message_id


def get_messages(session_id):
    connection = get_connection()
    rows = connection.execute(
    """
    SELECT id,session_id,role,content,created_at
    FROM messages
    WHERE session_id = ?
    ORDER BY id ASC
    """,
    (session_id,),
    ).fetchall()

    connection.close()
    return [dict(row) for row in rows]