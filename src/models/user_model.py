import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from utils.parse import parse_datetime

from models.database import db


@dataclass
class UserModel:
    user_id: str
    email: str
    password_hash: str
    name: str
    is_verified: bool = False
    is_default: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    verified_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None

    @staticmethod
    def _parse_datetime(value: str | None) -> Optional[datetime]:
        # Helper untuk mengubah string dari SQLite kembali menjadi object datetime.
        if value:
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None
        return None

    @staticmethod
    def create(email: str, password_hash: str, name: str) -> Optional["UserModel"]:
        user_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO users (
                    user_id, email, password_hash, name, 
                    created_at, is_verified, is_default
                )
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0, 0)
            """,
                (user_id, email, password_hash, name),
            )
            conn.commit()

            return UserModel(
                user_id=user_id,
                email=email,
                password_hash=password_hash,
                name=name,
                created_at=datetime.now(),
            )

        except sqlite3.IntegrityError:
            # Biasanya kena unique constraint pada email
            return None
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def find_by_email(email: str) -> Optional["UserModel"]:
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
        finally:
            conn.close()

        if row:
            return UserModel(
                user_id=row[0],
                email=row[1],
                password_hash=row[2],
                name=row[3],
                is_verified=bool(row[4]),
                is_default=bool(row[5]),
                created_at=parse_datetime(row[6]),
                verified_at=parse_datetime(row[7]),
                updated_at=parse_datetime(row[8]),
                last_login_at=parse_datetime(row[9]),
            )
        return None

    def mark_login(self) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()

        try:
            cursor.execute(
                """
                UPDATE users 
                SET last_login_at = ?, updated_at = ? 
                WHERE user_id = ?
            """,
                (now, now, self.user_id),
            )
            conn.commit()

            self.last_login_at = now
        finally:
            conn.close()

    def update_password(self, new_hash: str) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()

        try:
            cursor.execute(
                """
                UPDATE users 
                SET password_hash = ?, updated_at = ? 
                WHERE user_id = ?
            """,
                (new_hash, now, self.user_id),
            )
            conn.commit()

            self.password_hash = new_hash
            self.updated_at = now
            return True
        except sqlite3.Error:
            return False
        finally:
            conn.close()

    def rename(self, new_name: str) -> None:
        if self.name == new_name:
            return

        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "UPDATE users SET name = ? WHERE user_id = ?", (new_name, self.user_id)
            )
            conn.commit()
            self.name = new_name
        finally:
            conn.close()

    def verify(self) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()
        now = datetime.now()

        try:
            cursor.execute(
                """
                UPDATE users 
                SET is_verified = 1, verified_at = ?, updated_at = ? 
                WHERE user_id = ?
                """,
                (now, now, self.user_id),
            )
            conn.commit()

            self.is_verified = True
            self.verified_at = now
            self.updated_at = now
            return True
        except sqlite3.Error as e:
            print(f"Error verifying user: {e}")
            return False
        finally:
            conn.close()
