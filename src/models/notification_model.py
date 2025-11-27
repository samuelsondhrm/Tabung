import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from models.database import db
from utils.parse import parse_datetime


@dataclass
class Notification:
    notif_id: str
    user_id: str
    message: str
    schedule: datetime
    category: str
    is_sent: bool = False
    created_at: Optional[datetime] = None

    @staticmethod
    def create(user_id: str, message: str, schedule: datetime, category: str) -> bool:
        notif_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO notifications (notif_id, user_id, message, schedule, category, is_sent)
                VALUES (?, ?, ?, ?, ?, 0)
            """,
                (notif_id, user_id, message, schedule, category),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[DB][Notification] Error creating notification: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def get_due_notifications(user_id: str) -> List["Notification"]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            now = datetime.now()
            cursor.execute(
                """
                SELECT notif_id, user_id, message, schedule, category, is_sent, created_at
                FROM notifications 
                WHERE user_id = ? AND is_sent = 0 AND schedule <= ?
                ORDER BY schedule ASC
            """,
                (user_id, now),
            )

            rows = cursor.fetchall()
            notifs = []
            for r in rows:
                notifs.append(
                    Notification(
                        notif_id=r[0],
                        user_id=r[1],
                        message=r[2],
                        schedule=parse_datetime(r[3]) or now,
                        category=r[4],
                        is_sent=bool(r[5]),
                        created_at=parse_datetime(r[6]),
                    )
                )
            return notifs
        finally:
            conn.close()

    @staticmethod
    def mark_as_sent(notif_id: str) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE notifications SET is_sent = 1 WHERE notif_id = ?", (notif_id,)
            )
            conn.commit()
        finally:
            conn.close()
