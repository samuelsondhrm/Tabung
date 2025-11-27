from typing import Dict, Any, List, Optional
import sqlite3

from models.database import db
from models.transaction_model import TransactionModel
from models.goal_budget_model import GoalBudgetModel
from controllers.alert_controller import AlertController


class TransactionController:
    def __init__(self) -> None:
        self.alert_ctrl = AlertController()

    def get_user_accounts(self, user_id: str) -> List[Dict[str, Any]]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT account_id, name, type
                FROM financial_accounts
                WHERE user_id = ?
                ORDER BY is_default DESC, created_at ASC
                """,
                (user_id,),
            )
            rows = cursor.fetchall()
            return [{"account_id": r[0], "name": r[1], "type": r[2]} for r in rows]
        finally:
            conn.close()

    def add_transaction(
        self,
        user_id: str,
        tx_type: str,
        amount_str: str,
        category: str,
        account_id: str,
        date_str: str,
        time_str: str,
        note: str,
        goal_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not user_id:
            return {"success": False, "message": "User tidak valid (belum login)."}

        if tx_type not in ("Income", "Expense"):
            return {"success": False, "message": "Tipe transaksi tidak valid."}

        try:
            amount = float(str(amount_str).replace(".", "").replace(",", "."))
        except ValueError:
            return {"success": False, "message": "Nominal tidak valid."}

        if amount <= 0:
            return {"success": False, "message": "Nominal harus lebih besar dari 0."}

        if not category or not account_id or not date_str or not time_str:
            return {"success": False, "message": "Lengkapi semua kolom wajib."}

        if category == "Savings" and not goal_id:
            return {
                "success": False,
                "message": "Harap pilih tujuan tabungan (Saving Goal).",
            }

        tx = TransactionModel.create(
            user_id=user_id,
            account_id=account_id,
            category=category,
            type=tx_type,
            amount=amount,
            note=note or "",
            date=date_str,
            time=time_str,
            goal_id=goal_id,
        )

        if not tx:
            return {
                "success": False,
                "message": "Gagal menyimpan transaksi ke database.",
            }

        self._update_account_balance(account_id, amount, tx_type)

        if category == "Savings" and goal_id:
            GoalBudgetModel.update_goal_progress(goal_id, amount)

        alert_info = None
        if tx_type == "Expense" and category != "Savings":
            check_res = self.alert_ctrl.check_budget_status(user_id)
            if check_res.get("alert_triggered"):
                alert_info = check_res

        return {
            "success": True,
            "message": "Transaksi berhasil ditambahkan.",
            "data": tx,
            "alert": alert_info,
        }

    def _update_account_balance(
        self, account_id: str, amount: float, tx_type: str
    ) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            if tx_type == "Expense":
                cursor.execute(
                    "UPDATE financial_accounts SET balance = balance - ? WHERE account_id = ?",
                    (amount, account_id),
                )
            else:
                cursor.execute(
                    "UPDATE financial_accounts SET balance = balance + ? WHERE account_id = ?",
                    (amount, account_id),
                )
            conn.commit()
        except sqlite3.Error as e:
            print(f"[DB][Account] Error updating balance: {e}")
        finally:
            conn.close()

    def get_user_transactions(self, user_id: str, limit: int = 14, page: int = 1):
        offset = (page - 1) * limit
        return TransactionModel.find_by_user(user_id, limit=limit, offset=offset)
