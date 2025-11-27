from typing import Dict, Any, List, TypedDict

from models.database import db
from models.goal_budget_model import GoalBudgetModel


class StatisticsInfo(TypedDict):
    total_income: float
    total_expense: float
    net_balance: float


class ChartData(TypedDict):
    category: str
    total: float


class ReportService:
    def __init__(self) -> None:
        pass

    def get_total_income_expense(
        self, user_id: str, start_date: str, end_date: str
    ) -> StatisticsInfo:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            # Hitung Total Income
            cursor.execute(
                """
                SELECT SUM(amount) FROM transactions 
                WHERE user_id = ? AND type = 'Income' AND date BETWEEN ? AND ?
            """,
                (user_id, start_date, end_date),
            )
            total_income = cursor.fetchone()[0] or 0.0

            # Hitung Total Expense
            cursor.execute(
                """
                SELECT SUM(amount) FROM transactions 
                WHERE user_id = ? AND type = 'Expense' AND date BETWEEN ? AND ?
            """,
                (user_id, start_date, end_date),
            )
            total_expense = cursor.fetchone()[0] or 0.0

            return {
                "total_income": float(total_income),
                "total_expense": float(total_expense),
                "net_balance": float(total_income - total_expense),
            }
        finally:
            conn.close()

    def get_category_distribution(
        self, user_id: str, tx_type: str, start_date: str, end_date: str
    ) -> List[ChartData]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT category, SUM(amount) as total
                FROM transactions
                WHERE user_id = ? AND type = ? AND date BETWEEN ? AND ?
                GROUP BY category
                ORDER BY total DESC
            """,
                (user_id, tx_type, start_date, end_date),
            )

            rows = cursor.fetchall()
            return [{"category": row[0], "total": row[1]} for row in rows]
        finally:
            conn.close()

    def get_filtered_transactions(
        self, user_id: str, start_date: str, end_date: str
    ) -> List[Dict[str, Any]]:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT date, time, category, type, amount, note
                FROM transactions
                WHERE user_id = ? AND date BETWEEN ? AND ?
                ORDER BY date DESC, time DESC
            """,
                (user_id, start_date, end_date),
            )

            rows = cursor.fetchall()
            return [
                {
                    "date": r[0],
                    "category": r[1],
                    "type": r[2],
                    "amount": r[3],
                    "note": r[4],
                }
                for r in rows
            ]
        finally:
            conn.close()

    def get_savings_progress(self, user_id: str) -> Dict[str, Any]:
        goals = GoalBudgetModel.get_goals(user_id)
        current_savings = sum(g.current_amount for g in goals)

        target = sum(g.target_amount for g in goals)

        progress_percent = 0.0
        if target > 0:
            progress_percent = (current_savings / target) * 100

        return {
            "current_savings": current_savings,
            "target": target,
            "progress_percent": round(progress_percent, 2),
            "status": "On Track" if progress_percent >= 100 else "In Progress",
        }
