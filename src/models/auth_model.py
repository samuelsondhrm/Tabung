import sqlite3
import uuid
from datetime import datetime, timedelta

from models.database import db
from models.user_model import UserModel
from utils.parse import parse_datetime


class AuthModel:
    def __init__(self):
        pass

    def is_email_available(self, email: str) -> bool:
        user = UserModel.find_by_email(email)
        return user is None

    def is_name_available(self, name: str) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM users WHERE name = ? LIMIT 1",
                (name,),
            )
            return cursor.fetchone() is None
        finally:
            conn.close()

    def generate_otp(self, email: str, purpose: str) -> str:
        code = str(uuid.uuid4().int)[-6:]
        expires_at = datetime.now() + timedelta(minutes=10)

        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO otp_codes (code, email, purpose, expires_at, issued_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (code, email, purpose, expires_at),
            )
            conn.commit()
            return code
        except sqlite3.Error as e:
            print(f"Error saving OTP: {e}")
            return ""
        finally:
            conn.close()

    def validate_otp(self, email: str, purpose: str, code: str) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT code, expires_at, consumed, attempts
            FROM otp_codes
            WHERE email = ? AND purpose = ?
            ORDER BY issued_at DESC LIMIT 1
            """,
            (email, purpose),
        )
        otp_data = cursor.fetchone()
        conn.close()

        if not otp_data:
            return False

        stored_code, expires_at_str, consumed, attempts = otp_data
        expires_at = parse_datetime(expires_at_str)

        if (
            stored_code != code
            or consumed == 1
            or (expires_at and expires_at < datetime.now())
        ):
            return False
        return True

    def consume_otp(self, code: str) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE otp_codes SET consumed = 1 WHERE code = ?",
            (code,),
        )
        conn.commit()
        conn.close()

    def issue_session(self, user_id: str) -> str:
        session_id = str(uuid.uuid4())
        expires_at = datetime.now() + timedelta(hours=24)

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO sessions (session_id, user_id, issued_at, expired_at, revoked)
            VALUES (?, ?, CURRENT_TIMESTAMP, ?, 0)
            """,
            (session_id, user_id, expires_at),
        )
        conn.commit()
        conn.close()

        return session_id

    def revoke_session(self, session_id: str) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()
        cursor.execute(
            """
            UPDATE sessions 
            SET revoked = 1, expired_at = ?
            WHERE session_id = ?
            """,
            (now, session_id),
        )
        conn.commit()
        conn.close()
