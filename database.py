import sqlite3
from datetime import datetime

conn = sqlite3.connect("concerts.db")
cursor = conn.cursor()

# Артисты
cursor.execute("""
CREATE TABLE IF NOT EXISTS artists (
    name TEXT UNIQUE
)
""")

# Концерты
cursor.execute("""
CREATE TABLE IF NOT EXISTS concerts (
    url TEXT UNIQUE,
    artist TEXT,
    title TEXT,
    date TEXT,
    place TEXT,
    first_seen TEXT
)
""")

conn.commit()


def add_artist(name):
    cursor.execute(
        "INSERT OR IGNORE INTO artists VALUES (?)",
        (name,)
    )
    conn.commit()


def remove_artist(name):
    cursor.execute(
        "DELETE FROM artists WHERE name=?",
        (name,)
    )
    conn.commit()


def get_artists():
    cursor.execute("SELECT name FROM artists")
    return [row[0] for row in cursor.fetchall()]


def concert_exists(url):

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM concerts WHERE url=?",
        (url,)
    )

    result = cursor.fetchone()

    conn.close()

    return result is not None


def save_concert(concert):

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO concerts
        (url, artist, title, date, place, first_seen)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            concert["url"],
            concert["artist"],
            concert["title"],
            concert["date"],
            concert["place"],
            datetime.now().strftime("%d.%m.%Y %H:%M")
        )
    )

    conn.commit()
    conn.close()


def get_all_concerts():

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT artist, title, date, place, url
        FROM concerts
        ORDER BY artist, date
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows


def clear_concerts():

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM concerts")

    conn.commit()
    conn.close()


def find_concerts_by_artist(name):

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT artist, title, date, place, url
        FROM concerts
    """)

    concerts = cursor.fetchall()

    conn.close()

    result = []

    name = name.lower()

    for artist, title, date, place, url in concerts:

        if name in artist.lower() or name in title.lower():

            result.append(
                (artist, title, date, place, url)
            )

    return result


def clear_artists():

    conn = sqlite3.connect("concerts.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM artists"
    )

    conn.commit()
    conn.close()