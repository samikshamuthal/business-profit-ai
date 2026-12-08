
import bcrypt
from database.postgres_manager import get_postgres_connection
import secrets
from datetime import datetime, timedelta
from src.email_utils import send_otp_email

def register_user(email, password):
    conn = get_postgres_connection()
    cursor = conn.cursor()

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:
        cursor.execute(
            """
            INSERT INTO users (email, password_hash)
            VALUES (%s, %s)
            RETURNING id
            """,
            (email.strip().lower(), password_hash)
        )

        user_id = cursor.fetchone()[0]
        conn.commit()
        return user_id

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def login_user(email, password):
    conn = get_postgres_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE email = %s",
            (email.strip().lower(),)
        )

        user = cursor.fetchone()

        if user and bcrypt.checkpw(
            password.encode("utf-8"),
            user[1].encode("utf-8")
        ):
            return user[0]

        return None

    finally:
        cursor.close()
        conn.close()


def request_password_reset(email):
    email = email.strip().lower()

    conn = get_postgres_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()

        if not user:
            return False

        user_id = user[0]

        otp = str(secrets.randbelow(900000) + 100000)
        otp_hash = bcrypt.hashpw(
            otp.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        expires_at = datetime.utcnow() + timedelta(minutes=5)

        cursor.execute("""
            INSERT INTO password_reset_otps
            (user_id, otp_hash, expires_at, attempts)
            VALUES (%s, %s, %s, 0)
            ON CONFLICT (user_id)
            DO UPDATE SET
                otp_hash = EXCLUDED.otp_hash,
                expires_at = EXCLUDED.expires_at,
                attempts = 0,
                created_at = CURRENT_TIMESTAMP
        """, (user_id, otp_hash, expires_at))

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

    send_otp_email(email, otp)
    return True


def reset_password(email, otp, new_password):
    email = email.strip().lower()

    conn = get_postgres_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT u.id, p.otp_hash, p.expires_at, p.attempts
            FROM users u
            JOIN password_reset_otps p
            ON u.id = p.user_id
            WHERE u.email = %s
        """, (email,))

        record = cursor.fetchone()

        if not record:
            return False

        user_id, otp_hash, expires_at, attempts = record

        if expires_at <= datetime.utcnow() or attempts >= 5:
            cursor.execute(
                "DELETE FROM password_reset_otps WHERE user_id = %s",
                (user_id,)
            )
            conn.commit()
            return False

        if not bcrypt.checkpw(
            otp.encode("utf-8"),
            otp_hash.encode("utf-8")
        ):
            cursor.execute("""
                UPDATE password_reset_otps
                SET attempts = attempts + 1
                WHERE user_id = %s
            """, (user_id,))
            conn.commit()
            return False

        new_hash = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (new_hash, user_id)
        )

        cursor.execute(
            "DELETE FROM password_reset_otps WHERE user_id = %s",
            (user_id,)
        )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
