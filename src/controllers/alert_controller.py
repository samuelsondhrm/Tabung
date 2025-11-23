# src/controllers/alert_controller.py
from typing import Dict, Any
from datetime import datetime
from models.profile_model import ProfileModel
from models.transaction_model import TransactionModel
from models.alert_model import AlertModel


class AlertController:
    def __init__(self):
        self.threshold_percentage = 0.8

    def check_budget_status(self, user_id: str) -> Dict[str, Any]:
        # 1. Ambil Profil & Budget
        profile = ProfileModel.get_profile(user_id)
        if not profile:
            return {"success": False, "alert_triggered": False}

        budget = profile.target_savings
        if budget <= 0:
            return {"success": False, "alert_triggered": False}

        # 2. Hitung Pengeluaran
        total_expense = TransactionModel.get_total_expense(user_id)
        threshold_val = budget * self.threshold_percentage

        # 3. Cek Kondisi
        if total_expense >= threshold_val:
            msg = (
                f"PERINGATAN: Pengeluaran ({total_expense:,.0f}) "
                f"melebihi {self.threshold_percentage*100:.0f}% "
                f"dari anggaran ({budget:,.0f})!"
            )
            condition = f"Expense >= {self.threshold_percentage} * Budget"

            # [LOGIKA PENCEGAH SPAM]
            # Cek apakah sudah ada alert serupa bulan ini di DB?
            # Agar database tidak penuh dengan alert yang sama.
            current_month = datetime.now().strftime("%Y-%m")
            existing_alerts = AlertModel.get_alerts_by_user(user_id)

            is_duplicate = False
            for alert in existing_alerts:
                if (
                    alert.triggered_at.strftime("%Y-%m") == current_month
                    and "anggaran" in alert.message.lower()
                ):
                    is_duplicate = True
                    break

            # Jika belum ada di DB bulan ini, simpan.
            if not is_duplicate:
                AlertModel.create_alert(user_id, msg, condition)

            # PENTING: Tetap return True agar UI
            # bisa menampilkan notifikasi (SnackBar/Popup)
            # meskipun tidak disimpan lagi ke DB (karena duplikat).
            return {
                "success": True,
                "alert_triggered": True,
                "message": msg,
                "is_new_record": not is_duplicate,
            }

        return {"success": True, "alert_triggered": False}

    def get_user_alerts(self, user_id: str) -> Dict[str, Any]:
        alerts = AlertModel.get_alerts_by_user(user_id)
        return {"success": True, "data": alerts}
