import uuid
import sqlite3
from dataclasses import dataclass
from typing import List, Optional
from models.database import db


@dataclass
class CategoryBudget:
    budget_id: str
    user_id: str
    category: str
    limit_amount: float
    image_path: str = "assets/icons/default_budget.png"
    spent_amount: float = 0.0


@dataclass
class SavingGoal:
    goal_id: str
    user_id: str
    name: str
    target_amount: float
    current_amount: float
    image_path: str = "assets/icons/default_goal.png"


class GoalBudgetModel:
    # --- SAVING GOALS ---
    @staticmethod
    def add_goal(
        user_id: str, name: str, target: float, image: Optional[str] = None
    ) -> bool:
        goal_id = str(uuid.uuid4())
        # Gunakan image jika ada, jika tidak pakai default
        final_image = image if image else "assets/icons/default_goal.png"

        conn = db.get_connection()
        try:
            conn.execute(
                """
                INSERT INTO saving_goals (goal_id, user_id, name, target_amount, current_amount, image_path)
                VALUES (?, ?, ?, ?, 0, ?)
            """,
                (goal_id, user_id, name, target, final_image),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error adding goal: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def get_goals(user_id: str) -> List[SavingGoal]:
        conn = db.get_connection()
        try:
            cursor = conn.execute(
                "SELECT goal_id, user_id, name, target_amount, current_amount, image_path FROM saving_goals WHERE user_id = ?",
                (user_id,),
            )
            return [SavingGoal(*r) for r in cursor.fetchall()]
        finally:
            conn.close()

    # --- CATEGORY BUDGETS ---
    @staticmethod
    def set_category_budget(
        user_id: str, category: str, limit: float, image: Optional[str] = None
    ) -> bool:
        budget_id = str(uuid.uuid4())
        # Placeholder agar variabel image terpakai (untuk pengembangan selanjutnya jika tabel budget support image)
        _ = image

        conn = db.get_connection()
        try:
            conn.execute(
                """
                INSERT INTO category_budgets (budget_id, user_id, category, limit_amount)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, category) 
                DO UPDATE SET limit_amount = excluded.limit_amount
            """,
                (budget_id, user_id, category, limit),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error setting budget: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def get_budgets(user_id: str) -> List[CategoryBudget]:
        conn = db.get_connection()
        try:
            cursor = conn.execute(
                "SELECT budget_id, user_id, category, limit_amount FROM category_budgets WHERE user_id = ?",
                (user_id,),
            )
            raw_data = cursor.fetchall()

            budgets = []
            for r in raw_data:
                cur = conn.execute(
                    """
                    SELECT SUM(amount) FROM transactions 
                    WHERE user_id = ? AND category = ? AND type = 'Expense'
                """,
                    (user_id, r[2]),
                )
                spent = cur.fetchone()[0] or 0.0

                img = "assets/icons/default_budget.png"

                budgets.append(
                    CategoryBudget(
                        budget_id=r[0],
                        user_id=r[1],
                        category=r[2],
                        limit_amount=r[3],
                        image_path=img,
                        spent_amount=spent,
                    )
                )
            return budgets
        finally:
            conn.close()

    @staticmethod
    def update_goal_progress(goal_id: str, amount: float) -> bool:
        conn = db.get_connection()
        try:
            conn.execute(
                """
                UPDATE saving_goals 
                SET current_amount = current_amount + ? 
                WHERE goal_id = ?
            """,
                (amount, goal_id),
            )
            conn.commit()
            return True
        except sqlite3.Error:
            return False
        finally:
            conn.close()
