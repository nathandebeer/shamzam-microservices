import sqlite3

class TrackRepository:
    """
    A repository for performing CRUD operations on the 'tracks' table
    in the catalogue database.
    """
    def __init__(self, database="catalogue.db"):
        self.database = database
        self.make_table()

    def make_table(self):
        """
        Create the 'tracks' table if it does not already exist.
        The table stores id, title, artist, and audio_base64.
        """
        with sqlite3.connect(self.database) as connection:
            cursor = connection.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tracks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    artist TEXT NOT NULL,
                    audio_base64 TEXT
                )
            ''')
            connection.commit()

    def insert(self, data):
        """
        Insert a new track into the 'tracks' table.
        Expects a dictionary with keys: 'title', 'artist', and optionally 'audio_base64'.
        Returns the new track's id.
        """
        with sqlite3.connect(self.database) as connection:
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO tracks (title, artist, audio_base64) VALUES (?, ?, ?)",
                (data["title"], data["artist"], data.get("audio_base64"))
            )
            connection.commit()
            return cursor.lastrowid

    def list_all(self):
        """
        Retrieve all tracks from the 'tracks' table.
        Returns a list of dictionaries.
        """
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM tracks")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def delete(self, track_id):
        """
        Delete the track with the specified track_id.
        Returns the number of rows affected (should be 1 if successful, 0 if not found).
        """
        with sqlite3.connect(self.database) as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM tracks WHERE id = ?", (track_id,))
            connection.commit()
            return cursor.rowcount
        