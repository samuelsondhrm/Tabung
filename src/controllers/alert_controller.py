from typing import Dict, Any
from models.profile_model import ProfileModel
from models.transaction_model import TransactionModel
from models.alert_model import AlertModel


class AlertController:
    def __init__(self):
        # Ambang batas default (misal: 80% dari budget/target trigger alert)
        self.threshold_percentage = 0.8

    def check_budget_status(self, user_id: str) -> Dict[str, Any]:
        """
        Mengecek apakah pengeluaran melebihi threshold dari target/budget.
        """
        # 1. Ambil Data Profil (untuk mendapatkan target/budget)
        profile = ProfileModel.get_profile(user_id)
        if not profile:
            return {"success": False, "message": "Profil tidak ditemukan."}

        budget = profile.target_savings

        if budget <= 0:
            return {"success": False, "message": "Target/Budget belum diset."}

        # 2. Hitung Total Pengeluaran
        total_expense = TransactionModel.get_total_expense(user_id)

        # 3. Evaluasi Kondisi
        threshold_val = budget * self.threshold_percentage

        status_msg = f"Pengeluaran: Rp{total_expense:,.0f} / Budget: Rp{budget:,.0f}"

        # Jika pengeluaran >= 80% dari target, buat alert
        if total_expense >= threshold_val:
            msg = f"PERINGATAN: Anda telah menggunakan lebih dari {self.threshold_percentage*100}% anggaran!"
            condition = f"Expense ({total_expense}) >= {self.threshold_percentage} * Budget ({budget})"

            # Simpan Alert ke Database
            new_alert = AlertModel.create_alert(user_id, msg, condition)

            return {
                "success": True,
                "alert_triggered": True,
                "message": msg,
                "data": new_alert,
                "debug_info": status_msg,
            }

        return {
            "success": True,
            "alert_triggered": False,
            "message": "Anggaran masih aman.",
            "debug_info": status_msg,
        }

    def get_user_alerts(self, user_id: str) -> Dict[str, Any]:
        alerts = AlertModel.get_alerts_by_user(user_id)
        return {"success": True, "data": alerts}
