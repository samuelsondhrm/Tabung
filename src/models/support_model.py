from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from models.database import db
from utils.parse import parse_datetime


@dataclass
class SupportRequest:
    request_id: str
    user_id: str
    email: str
    category: str
    subject: str
    message: str
    status: str
    created_at: Optional[datetime]


class SupportModel:
    def __init__(self) -> None:
        pass

    def create_request(
        self,
        user_id: str,
        email: str,
        category: str,
        subject: str,
        message: str,
    ) -> bool:
        request_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO support_requests (
                    request_id,
                    user_id,
                    email,
                    category,
                    subject,
                    message,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, 'OPEN', CURRENT_TIMESTAMP)
                """,
                (request_id, user_id, email, category, subject, message),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[SupportModel] Failed to save support request: {e}")
            return False
        finally:
            conn.close()

    def list_user_requests(self, user_id: str, limit: int = 3) -> List[SupportRequest]:
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT request_id, user_id, email, category, subject, message,
                       status, created_at
                FROM support_requests
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (user_id, limit),
            )
            rows = cursor.fetchall()
        finally:
            conn.close()

        results: List[SupportRequest] = []
        for row in rows:
            created = parse_datetime(row[7]) if row[7] else None
            results.append(
                SupportRequest(
                    request_id=row[0],
                    user_id=row[1],
                    email=row[2],
                    category=row[3],
                    subject=row[4],
                    message=row[5],
                    status=row[6],
                    created_at=created,
                )
            )
        return results
