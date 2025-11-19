import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from models.database import db
from utils.parse import parse_datetime


@dataclass
class FinancialAccount:
    account_id: str
    user_id: str
    name: str
    type: str
    balance: float
    is_default: bool
    account_number: Optional[str] = None


@dataclass
class Category:
    category_id: str
    user_id: str
    name: str
    type: str


@dataclass
class ProfileModel:
    user_id: str
    target_savings: float
    accounts: List[FinancialAccount] = field(default_factory=list)
    categories: List[Category] = field(default_factory=list)
    updated_at: Optional[datetime] = None

    @staticmethod
    def get_profile(user_id: str) -> Optional["ProfileModel"]:
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT target_savings, updated_at FROM profiles WHERE user_id = ?",
                (user_id,),
            )
            row = cursor.fetchone()

            if not row:
                return ProfileModel(user_id=user_id, target_savings=0.0)

            target_savings = row[0]
            updated_at = parse_datetime(row[1])

            cursor.execute(
                "SELECT * FROM financial_accounts WHERE user_id = ?", (user_id,)
            )
            account_rows = cursor.fetchall()
            accounts = []
            for r in account_rows:
                accounts.append(
                    FinancialAccount(
                        account_id=r[0],
                        user_id=r[1],
                        name=r[2],
                        type=r[3],
                        balance=r[4],
                        account_number=r[5],
                        is_default=bool(r[6]),
                    )
                )

            cursor.execute("SELECT * FROM categories WHERE user_id = ?", (user_id,))
            cat_rows = cursor.fetchall()
            categories = []
            for r in cat_rows:
                categories.append(
                    Category(category_id=r[0], user_id=r[1], name=r[2], type=r[3])
                )

            return ProfileModel(
                user_id=user_id,
                target_savings=target_savings,
                accounts=accounts,
                categories=categories,
                updated_at=updated_at,
            )
        finally:
            conn.close()

    @staticmethod
    def update_target(user_id: str, target: float) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO profiles (user_id, target_savings, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id) DO UPDATE SET
                    target_savings = excluded.target_savings,
                    updated_at = CURRENT_TIMESTAMP
            """,
                (user_id, target),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating target: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def add_account(
        user_id: str,
        name: str,
        acc_type: str,
        balance: float,
        acc_number: Optional[str] = None,
    ) -> bool:
        account_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM financial_accounts WHERE user_id = ?", (user_id,)
            )
            count = cursor.fetchone()[0]
            is_default = 1 if count == 0 else 0

            cursor.execute(
                """
                INSERT INTO financial_accounts (account_id, user_id, name, type, balance, account_number, is_default)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (account_id, user_id, name, acc_type, balance, acc_number, is_default),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error adding account: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def add_category(user_id: str, name: str, cat_type: str) -> bool:
        category_id = str(uuid.uuid4())
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                    INSERT INTO categories (category_id, user_id, name, type)
                    VALUES (?, ?, ?, ?)
                """,
                (category_id, user_id, name, cat_type),
            )
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error adding category: {e}")
            return False
        finally:
            conn.close()
