import sqlite3
import uuid
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from models.database import db


class TransactionCategory:
    FOOD = "Food"
    SHOPPING = "Shopping"
    SAVINGS = "Savings"
    BILLS = "Bills"
    ENTERTAINMENT = "Entertainment"
    OTHER = "Other"
    SALARY = "Salary"
    ALLOWANCE = "Allowance"

    @classmethod
    def list(cls):
        return [
            cls.FOOD,
            cls.SHOPPING,
            cls.SAVINGS,
            cls.BILLS,
            cls.ENTERTAINMENT,
            cls.OTHER,
            cls.SALARY,
            cls.ALLOWANCE,
        ]


@dataclass
class TransactionModel:
    transaction_id: str
    user_id: str
    account_id: str
    category: str
    type: str
    amount: float
    note: str
    date: str
    time: str
    goal_id: Optional[str] = None

    @staticmethod
    def create(
        user_id: str,
        account_id: str,
        category: str,
        type: str,
        amount: float,
        note: str,
        date: str,
        time: str,
        goal_id: Optional[str] = None,
    ) -> Optional["TransactionModel"]:
        if category not in TransactionCategory.list():
            print(f"[Validation] Invalid category: {category}")
            return None

        tx_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO transactions (
                    transaction_id, user_id, account_id, category,
                    type, amount, note, date, time, goal_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx_id,
                    user_id,
                    account_id,
                    category,
                    type,
                    amount,
                    note,
                    date,
                    time,
                    goal_id,
                ),
            )
            conn.commit()
            return TransactionModel(
                transaction_id=tx_id,
                user_id=user_id,
                account_id=account_id,
                category=category,
                type=type,
                amount=amount,
                note=note,
                date=date,
                time=time,
                goal_id=goal_id,
            )
        except sqlite3.Error as e:
            print(f"[DB][Transaction] Error inserting transaction: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def find_by_user(
        user_id: str, limit: int = 50, offset: int = 0
    ) -> List[Dict[str, Any]]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT t.transaction_id,
                       t.date,
                       t.time,
                       t.category,
                       t.note,
                       a.name AS account_name,
                       t.type,
                       t.amount
                FROM transactions t
                JOIN financial_accounts a ON t.account_id = a.account_id
                WHERE t.user_id = ?
                ORDER BY t.date DESC, t.time DESC
                LIMIT ? OFFSET ?
                """,
                (user_id, limit, offset),
            )
            rows = cursor.fetchall()
            result = []
            for r in rows:
                result.append(
                    {
                        "transaction_id": r[0],
                        "date": r[1],
                        "time": r[2],
                        "category": r[3],
                        "note": r[4],
                        "method": r[5],
                        "type": r[6],
                        "amount": r[7],
                    }
                )
            return result
        finally:
            conn.close()

    @staticmethod
    def get_total_expense(user_id: str) -> float:
        """Total pengeluaran bulan ini (sama dengan halaman Budget)"""
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT SUM(amount) FROM transactions
                WHERE user_id = ? AND type = 'Expense'
                  AND date BETWEEN date('now', 'localtime', 'start of month')
                               AND date('now', 'localtime')
                """,
                (user_id,),
            )
            result = cursor.fetchone()[0]
            return float(result) if result else 0.0
        except sqlite3.Error as e:
            print(f"[DB][Transaction] Error calculating total expense: {e}")
            return 0.0
        finally:
            conn.close()
