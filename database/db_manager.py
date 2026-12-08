
from pathlib import Path
import shutil
import pandas as pd

from database.postgres_manager import get_postgres_connection


# ---------------- PROJECT PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOADS_DIR = BASE_DIR / "data" / "uploads"
CLEANED_DIR = BASE_DIR / "data" / "cleaned"


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    return get_postgres_connection()


# ---------------- CREATE TABLES ----------------

def create_tables():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS uploaded_files (
                    id BIGSERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                    filename TEXT,
                    file_path TEXT,
                    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cleaning_history (
                    id BIGSERIAL PRIMARY KEY,
                    file_id BIGINT
                        REFERENCES uploaded_files(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                    missing_values INTEGER,
                    duplicate_rows INTEGER,
                    cleaned_file_path TEXT,
                    cleaning_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS prediction_history (
                    id BIGSERIAL PRIMARY KEY,
                    file_id BIGINT
                        REFERENCES uploaded_files(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                    predicted_profit DOUBLE PRECISION,
                    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- INITIALIZE DATABASE ----------------

def initialize_database():
    create_tables()


# ---------------- SAVE UPLOADED FILE ----------------

def save_uploaded_file(uploaded_file, user_id):

    user_folder = UPLOADS_DIR / str(user_id)
    user_folder.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(uploaded_file.name).name
    file_path = user_folder / safe_filename

    file_path.write_bytes(uploaded_file.getvalue())

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO uploaded_files (
                    user_id,
                    filename,
                    file_path
                )
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (user_id, safe_filename, str(file_path))
            )

            file_id = cursor.fetchone()[0]

        conn.commit()
        return file_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- SAVE CLEANING HISTORY ----------------

def save_cleaning_history(
    file_id,
    missing_values,
    duplicate_rows,
    cleaned_file_path,
    user_id
):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                 INSERT INTO cleaning_history (
                 file_id,
                 user_id,
                 missing_values,
                 duplicate_rows,
                 cleaned_file_path
                 )
                 SELECT id, %s, %s, %s, %s
                 FROM uploaded_files
                 WHERE id = %s AND user_id = %s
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
                raise ValueError(
                    "File does not belong to this user."
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- SAVE PREDICTION HISTORY ----------------

def save_prediction_history(file_id, predicted_profit, user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO prediction_history (
                    file_id,
                    user_id,
                    predicted_profit
                )
                SELECT id, %s, %s
                FROM uploaded_files
                WHERE id = %s AND user_id = %s
                """,
                (user_id, predicted_profit, file_id, user_id)
            )

            if cursor.rowcount == 0:
                raise ValueError(
                    "File does not belong to this user."
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- GET PREDICTION HISTORY ----------------

def get_prediction_history(user_id):

    conn = get_connection()

    try:
        query = """
            SELECT
                id,
                file_id,
                predicted_profit,
                prediction_date
            FROM prediction_history
            WHERE user_id = %s
            ORDER BY prediction_date DESC
        """

        return pd.read_sql_query(
            query,
            conn,
            params=(user_id,)
        )

    finally:
        conn.close()


# ---------------- DASHBOARD STATISTICS ----------------

def get_dashboard_stats(user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                "SELECT COUNT(*) FROM uploaded_files WHERE user_id = %s",
                (user_id,)
            )
            total_uploads = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM cleaning_history WHERE user_id = %s",
                (user_id,)
            )
            total_cleanings = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM prediction_history WHERE user_id = %s",
                (user_id,)
            )
            total_predictions = cursor.fetchone()[0]

        return total_uploads, total_cleanings, total_predictions

    finally:
        conn.close()


# ---------------- COMPLETE ACTIVITY HISTORY ----------------

def get_activity_history(user_id):

    conn = get_connection()

    try:
        query = """
            SELECT
                filename AS "File Name",
                'Uploaded' AS "Activity",
                'Dataset uploaded successfully' AS "Details",
                upload_date AS "Date"
            FROM uploaded_files
            WHERE user_id = %s

            UNION ALL

            SELECT
                u.filename,
                'Cleaned',
                'Dataset cleaned successfully',
                c.cleaning_date
            FROM cleaning_history c
            JOIN uploaded_files u ON c.file_id = u.id
            WHERE c.user_id = %s AND u.user_id = %s

            UNION ALL

            SELECT
                u.filename,
                'Prediction',
                CONCAT('Predicted Value: ', p.predicted_profit::TEXT),
                p.prediction_date
            FROM prediction_history p
            JOIN uploaded_files u ON p.file_id = u.id
            WHERE p.user_id = %s AND u.user_id = %s

            ORDER BY 4 DESC
        """

        return pd.read_sql_query(
            query,
            conn,
            params=(
                user_id,
                user_id,
                user_id,
                user_id,
                user_id
            )
        )

    finally:
        conn.close()


# ---------------- DELETE USER HISTORY ----------------

def clear_all_history(user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                "DELETE FROM prediction_history WHERE user_id = %s",
                (user_id,)
            )

            cursor.execute(
                "DELETE FROM cleaning_history WHERE user_id = %s",
                (user_id,)
            )

            cursor.execute(
                "DELETE FROM uploaded_files WHERE user_id = %s",
                (user_id,)
            )

        conn.commit()

        user_folder = UPLOADS_DIR / str(user_id)

        if user_folder.exists():
            shutil.rmtree(user_folder, ignore_errors=True)

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- CREATE DATABASE AUTOMATICALLY ----------------

if __name__ == "__main__":

    initialize_database()

    print("Neon database initialized successfully!")
