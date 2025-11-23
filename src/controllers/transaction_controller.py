# src/controllers/transaction_controller.py
from typing import Dict, Any, List
import sqlite3

from models.database import db
from models.transaction_model import TransactionModel

# [PENTING] Baris ini sebelumnya hilang, sehingga menyebabkan NameError
from controllers.alert_controller import AlertController


class TransactionController:
    def __init__(self) -> None:
        # Inisialisasi AlertController agar bisa dipanggil saat transaksi dibuat
        self.alert_ctrl = AlertController()

    # helper untuk dropdown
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

    def get_user_categories(self, user_id: str, tx_type: str) -> List[Dict[str, Any]]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT category_id, name
                FROM categories
                WHERE user_id = ? AND type = ?
                ORDER BY created_at ASC
                """,
                (user_id, tx_type),
            )
            rows = cursor.fetchall()
            return [{"category_id": r[0], "name": r[1]} for r in rows]
        finally:
            conn.close()

    def add_transaction(
        self,
        user_id: str,
        tx_type: str,  # "Income" / "Expense"
        amount_str: str,
        category_id: str,
        account_id: str,
        date_str: str,  # "YYYY-MM-DD"
        time_str: str,  # "HH:MM"
        note: str,
    ) -> Dict[str, Any]:
        # 1. basic validation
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

        if not category_id or not account_id or not date_str or not time_str:
            return {"success": False, "message": "Lengkapi semua kolom wajib."}

        # 2. simpan transaksi
        tx = TransactionModel.create(
            user_id=user_id,
            account_id=account_id,
            category_id=category_id,
            type=tx_type,
            amount=amount,
            note=note or "",
            date=date_str,
            time=time_str,
        )

        if not tx:
            return {
                "success": False,
                "message": "Gagal menyimpan transaksi ke database.",
            }

        # 3. update saldo akun
        self._update_account_balance(account_id, amount, tx_type)

        # 4. CEK ALERT SECARA OTOMATIS (Integrasi Use Case 06)
        # Jika transaksi adalah Expense, kita cek apakah budget jebol
        alert_info = None
        if tx_type == "Expense":
            # Panggil AlertController yang sudah di-init di __init__
            check_res = self.alert_ctrl.check_budget_status(user_id)
            if check_res.get("alert_triggered"):
                alert_info = check_res

        return {
            "success": True,
            "message": "Transaksi berhasil ditambahkan.",
            "data": tx,
            "alert": alert_info,  # Kirim info alert ke View
        }

    def _update_account_balance(
        self, account_id: str, amount: float, tx_type: str
    ) -> None:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            if tx_type == "Expense":
                cursor.execute(
                    """
                    UPDATE financial_accounts
                    SET balance = balance - ?
                    WHERE account_id = ?
                    """,
                    (amount, account_id),
                )
            else:  # Income
                cursor.execute(
                    """
                    UPDATE financial_accounts
                    SET balance = balance + ?
                    WHERE account_id = ?
                    """,
                    (amount, account_id),
                )
            conn.commit()
        except sqlite3.Error as e:
            print(f"[DB][Account] Error updating balance: {e}")
        finally:
            conn.close()

    # untuk tabel di Transactions page
    def get_user_transactions(self, user_id: str, limit: int = 14, page: int = 1):
        offset = (page - 1) * limit
        return TransactionModel.find_by_user(user_id, limit=limit, offset=offset)
