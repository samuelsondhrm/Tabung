import uuid
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from models.database import db
from utils.parse import parse_datetime


@dataclass
class Alert:
    alert_id: str
    user_id: str
    message: str
    trigger_condition: str
    triggered_at: datetime


class AlertModel:
    @staticmethod
    def create_alert(user_id: str, message: str, condition: str) -> Optional[Alert]:
        alert_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO alerts (alert_id, user_id, message, trigger_condition, triggered_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (alert_id, user_id, message, condition),
            )
            conn.commit()
            return Alert(
                alert_id=alert_id,
                user_id=user_id,
                message=message,
                trigger_condition=condition,
                triggered_at=datetime.now(),
            )
        except sqlite3.Error as e:
            print(f"[DB][Alert] Error creating alert: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def get_alerts_by_user(user_id: str) -> List[Alert]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT * FROM alerts WHERE user_id = ? ORDER BY triggered_at DESC",
                (user_id,),
            )
            rows = cursor.fetchall()
            alerts = []
            for r in rows:
                alerts.append(
                    Alert(
                        alert_id=r[0],
                        user_id=r[1],
                        message=r[2],
                        trigger_condition=r[3],
                        triggered_at=parse_datetime(r[4]) or datetime.now(),
                    )
                )
            return alerts
        finally:
            conn.close()
