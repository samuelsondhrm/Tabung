from typing import Dict, Any, List
from datetime import datetime, timedelta

from models.notification_model import Notification


class NotificationManager:
    def __init__(self) -> None:
        pass

    def set_daily_reminder(
        self, user_id: str, time_str: str, category: str = "Daily Reminder"
    ) -> Dict[str, Any]:
        if not user_id:
            return {"success": False, "message": "User ID tidak valid."}

        try:
            target_time = datetime.strptime(time_str, "%H:%M").time()
            now = datetime.now()
            schedule = datetime.combine(now.date(), target_time)

            if schedule <= now:
                schedule = schedule + timedelta(days=1)

            message = f"Pengingat: Jangan lupa catat transaksi harian Anda untuk kategori {category}!"

            if Notification.create(user_id, message, schedule, category):
                return {
                    "success": True,
                    "message": f"Pengingat harian diset untuk pukul {time_str}",
                }
            return {"success": False, "message": "Gagal menyimpan pengingat."}

        except ValueError:
            return {"success": False, "message": "Format waktu salah. Gunakan HH:MM"}

    def trigger_reminders(self, user_id: str) -> List[Dict[str, Any]]:
        due_notifs = Notification.get_due_notifications(user_id)
        results = []

        for notif in due_notifs:
            results.append(
                {
                    "id": notif.notif_id,
                    "category": notif.category,
                    "message": notif.message,
                    "time": notif.schedule.strftime("%H:%M"),
                }
            )

            Notification.mark_as_sent(notif.notif_id)

            if notif.category == "Daily Reminder":
                next_schedule = notif.schedule + timedelta(days=1)
                Notification.create(
                    user_id, notif.message, next_schedule, notif.category
                )

        return results
