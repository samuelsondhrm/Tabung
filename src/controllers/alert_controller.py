# src/controllers/alert_controller.py
from typing import Dict, Any, List
from datetime import datetime

from models.transaction_model import TransactionModel
from models.alert_model import AlertModel, Alert
from models.goal_budget_model import GoalBudgetModel


class AlertController:
    def check_budget_status(self, user_id: str) -> Dict[str, Any]:
        # 1. Hitung Total Budget Real-time
        budgets = GoalBudgetModel.get_budgets(user_id)
        total_budget_limit = sum(b.limit_amount for b in budgets)

        if total_budget_limit <= 0:
            return {"success": False, "alert_triggered": False}

        # 2. Hitung Pengeluaran
        total_expense = TransactionModel.get_total_expense(user_id)
        ratio = total_expense / total_budget_limit

        # 3. Ambil History Alert Bulan Ini
        current_month = datetime.now().strftime("%Y-%m")
        existing_alerts: List[Alert] = AlertModel.get_alerts_by_user(user_id)

        # Filter alert yang terjadi bulan ini saja
        this_month_alerts = [
            a
            for a in existing_alerts
            if a.triggered_at.strftime("%Y-%m") == current_month
        ]

        # Cek level mana yang sudah pernah dikirim
        has_alert_50 = any("50%" in a.message for a in this_month_alerts)
        has_alert_80 = any("80%" in a.message for a in this_month_alerts)

        msg = ""
        condition = ""
        should_trigger = False

        # 4. Logika Bertingkat
        if ratio >= 1.0:
            # Level > 100%: SELALU Trigger setiap transaksi
            msg = f"CRITICAL: Budget Habis! Pengeluaran ({total_expense:,.0f}) sudah {ratio * 100:.0f}% dari anggaran."
            condition = "Expense >= 100% Budget"
            should_trigger = True

        elif ratio >= 0.8 and not has_alert_80:
            # Level 80%: Trigger sekali saja
            msg = f"PERINGATAN: Pengeluaran ({total_expense:,.0f}) mencapai 80% dari anggaran."
            condition = "Expense >= 80% Budget"
            should_trigger = True

        elif ratio >= 0.5 and not has_alert_50:
            # Level 50%: Trigger sekali saja (dan jika belum kena 80%)
            if not has_alert_80:
                msg = f"INFO: Pengeluaran ({total_expense:,.0f}) mencapai 50% dari anggaran."
                condition = "Expense >= 50% Budget"
                should_trigger = True

        # 5. Eksekusi
        if should_trigger:
            # Simpan ke DB agar tercatat di Dashboard
            new_alert = AlertModel.create_alert(user_id, msg, condition)
            return {
                "success": True,
                "alert_triggered": True,
                "message": msg,
                "data": new_alert,
            }

        return {"success": True, "alert_triggered": False}

    def get_user_alerts(self, user_id: str) -> Dict[str, Any]:
        alerts = AlertModel.get_alerts_by_user(user_id)
        return {"success": True, "data": alerts}
