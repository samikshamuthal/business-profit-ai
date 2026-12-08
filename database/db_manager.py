
import sqlite3
from pathlib import Path
import pandas as pd


# ---------------- PROJECT PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_history.db"

UPLOADS_DIR = BASE_DIR / "data" / "uploads"

CLEANED_DIR = BASE_DIR / "data" / "cleaned"


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------------- CREATE TABLES ----------------

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uploaded_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT,
            file_path TEXT,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cleaning_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER,
            user_id INTEGER NOT NULL,
            missing_values INTEGER,
            duplicate_rows INTEGER,
            cleaned_file_path TEXT,
            cleaning_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (file_id) REFERENCES uploaded_files(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER,
            user_id INTEGER NOT NULL,
            predicted_profit REAL,
            prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (file_id) REFERENCES uploaded_files(id)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- DATABASE MIGRATION ----------------

def migrate_database():

    conn = get_connection()
    cursor = conn.cursor()

    tables = [
        "uploaded_files",
        "cleaning_history",
        "prediction_history"
    ]

    for table in tables:

        cursor.execute(f"PRAGMA table_info({table})")
        columns = [row[1] for row in cursor.fetchall()]

        if "user_id" not in columns:

            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN user_id INTEGER"
            )

    conn.commit()
    conn.close()


# ---------------- INITIALIZE DATABASE ----------------

def initialize_database():

    create_tables()
    migrate_database()


# ---------------- SAVE UPLOADED FILE ----------------

def save_uploaded_file(uploaded_file, user_id):

    user_folder = UPLOADS_DIR / str(user_id)
    user_folder.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(uploaded_file.name).name

    file_path = user_folder / safe_filename

    # Save file
    file_path.write_bytes(uploaded_file.getvalue())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO uploaded_files (
            user_id,
            filename,
            file_path
        )
        VALUES (?, ?, ?)
        """,
        (user_id, safe_filename, str(file_path))
    )

    file_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return file_id


# ---------------- SAVE CLEANING HISTORY ----------------

def save_cleaning_history(
    file_id,
    missing_values,
    duplicate_rows,
    cleaned_file_path,
    user_id
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO cleaning_history (
            file_id,
            user_id,
            missing_values,
            duplicate_rows,
            cleaned_file_path
        )
        SELECT id, ?, ?, ?, ?
        FROM uploaded_files
        WHERE id = ? AND user_id = ?
        """,
        (
            user_id,
            missing_values,
            duplicate_rows,
            cleaned_file_path,
            file_id,
            user_id
        )
    )

    if cursor.rowcount == 0:
        conn.close()
        raise ValueError("File does not belong to this user.")

    conn.commit()
    conn.close()


# ---------------- SAVE PREDICTION HISTORY ----------------

def save_prediction_history(file_id, predicted_profit, user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO prediction_history (
            file_id,
            user_id,
            predicted_profit
        )
        SELECT id, ?, ?
        FROM uploaded_files
        WHERE id = ? AND user_id = ?
        """,
        (user_id, predicted_profit, file_id, user_id)
    )

    if cursor.rowcount == 0:
        conn.close()
        raise ValueError("File does not belong to this user.")

    conn.commit()
    conn.close()


# ---------------- GET PREDICTION HISTORY ----------------

def get_prediction_history(user_id):

    conn = get_connection()

    query = """
        SELECT
            id,
            file_id,
            predicted_profit,
            prediction_date
        FROM prediction_history
        WHERE user_id = ?
        ORDER BY prediction_date DESC
    """

    history = pd.read_sql_query(query, conn, params=(user_id,))

    conn.close()

    return history


# ---------------- DASHBOARD STATISTICS ----------------

def get_dashboard_stats(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM uploaded_files WHERE user_id = ?",
        (user_id,)
    )
    total_uploads = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM cleaning_history WHERE user_id = ?",
        (user_id,)
    )
    total_cleanings = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM prediction_history WHERE user_id = ?",
        (user_id,)
    )
    total_predictions = cursor.fetchone()[0]

    conn.close()

    return total_uploads, total_cleanings, total_predictions


# ---------------- COMPLETE ACTIVITY HISTORY ----------------

def get_activity_history(user_id):

    conn = get_connection()

    query = """
        SELECT
            filename AS 'File Name',
            'Uploaded' AS 'Activity',
            'Dataset uploaded successfully' AS 'Details',
            upload_date AS 'Date'
        FROM uploaded_files
        WHERE user_id = ?

        UNION ALL

        SELECT
            u.filename,
            'Cleaned',
            'Dataset cleaned successfully',
            c.cleaning_date
        FROM cleaning_history c
        JOIN uploaded_files u ON c.file_id = u.id
        WHERE c.user_id = ? AND u.user_id = ?

        UNION ALL

        SELECT
            u.filename,
            'Prediction',
            'Predicted Value: ' || p.predicted_profit,
            p.prediction_date
        FROM prediction_history p
        JOIN uploaded_files u ON p.file_id = u.id
        WHERE p.user_id = ? AND u.user_id = ?

        ORDER BY 4 DESC
    """

    history = pd.read_sql_query(
        query,
        conn,
        params=(user_id, user_id, user_id, user_id, user_id)
    )

    conn.close()

    return history



# ---------------- DELETE USER HISTORY ----------------

def clear_all_history(user_id):

    import shutil

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Delete only this user's prediction records
        cursor.execute(
            "DELETE FROM prediction_history WHERE user_id = ?",
            (user_id,)
        )

        # Delete only this user's cleaning records
        cursor.execute(
            "DELETE FROM cleaning_history WHERE user_id = ?",
            (user_id,)
        )

        # Delete only this user's uploaded-file records
        cursor.execute(
            "DELETE FROM uploaded_files WHERE user_id = ?",
            (user_id,)
        )

        conn.commit()

        # Try to delete only this user's upload folder
        user_folder = UPLOADS_DIR / str(user_id)

        if user_folder.exists():
            shutil.rmtree(user_folder, ignore_errors=True)

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()



# ---------------- CREATE DATABASE AUTOMATICALLY ----------------

if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")
