from db.connection import execute_query


def fetch_plays():
    return execute_query("SELECT * FROM view_plays_detailed ORDER BY played_at DESC")


def fetch_platforms():
    return execute_query("SELECT * FROM platforms")


def fetch_artists():
    return execute_query("SELECT * FROM artists")


def fetch_tracks_by_plays():
    return execute_query("SELECT * FROM view_tracks_by_plays")


def fetch_imported_files():
    return execute_query("SELECT * FROM imported_files")


def insert_imported_file(filename, rows_read, rows_added):
    conn = None
    from db.connection import get_connection
    from mysql.connector import Error
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO imported_files (filename, imported_at, rows_read, rows_added) "
            "VALUES (%s, NOW(), %s, %s)",
            (filename, rows_read, rows_added)
        )
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"[DB ERROR] {e}")
        return None
    finally:
        if conn and conn.is_connected():
            conn.close()


def insert_plays_bulk(rows, file_id):
    conn = None
    from db.connection import get_connection
    from mysql.connector import Error
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT INTO plays (track_id, platform_id, file_id, played_at, ms_played, "
            "reason_start, reason_end, skipped, shuffle) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [(r['track_id'], r['platform_id'], file_id, r['played_at'], r['ms_played'],
              r['reason_start'], r['reason_end'], r['skipped'], r['shuffle']) for r in rows]
        )
        conn.commit()
        return len(rows)
    except Error as e:
        print(f"[DB ERROR] {e}")
        return 0
    finally:
        if conn and conn.is_connected():
            conn.close()
