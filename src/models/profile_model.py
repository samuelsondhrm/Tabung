import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from models.database import db
from utils.parse import parse_datetime


class FinancialAccountType:
    CASH = "Cash"
    E_WALLET = "E-Wallet"
    BANK_TRANSFER = "Bank Transfer"
    CREDIT_CARD = "Credit Card"
    INVESTMENT = "Investment"
    OTHER = "Other"

    @classmethod
    def list(cls):
        return [
            cls.CASH,
            cls.E_WALLET,
            cls.BANK_TRANSFER,
            cls.CREDIT_CARD,
            cls.INVESTMENT,
            cls.OTHER,
        ]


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
class ProfileModel:
    user_id: str
    monthly_budget: float
    target_savings: float
    accounts: List[FinancialAccount] = field(default_factory=list)
    updated_at: Optional[datetime] = None

    @staticmethod
    def get_profile(user_id: str) -> Optional["ProfileModel"]:
        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT monthly_budget, target_savings, updated_at FROM profiles WHERE user_id = ?",
                (user_id,),
            )
            row = cursor.fetchone()

            if not row:
                return ProfileModel(
                    user_id=user_id, monthly_budget=0.0, target_savings=0.0
                )

            monthly_budget = row[0]
            target_savings = row[1]
            updated_at = parse_datetime(row[2])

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

            return ProfileModel(
                user_id=user_id,
                monthly_budget=monthly_budget,
                target_savings=target_savings,
                accounts=accounts,
                updated_at=updated_at,
            )
        finally:
            conn.close()

    @staticmethod
    def update_targets(
        user_id: str, budget: Optional[float] = None, savings: Optional[float] = None
    ) -> bool:
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO profiles (user_id, monthly_budget, target_savings, updated_at)
                VALUES (?, 0, 0, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id) DO NOTHING
                """,
                (user_id,),
            )

            if budget is not None:
                cursor.execute(
                    "UPDATE profiles SET monthly_budget = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                    (budget, user_id),
                )

            if savings is not None:
                cursor.execute(
                    "UPDATE profiles SET target_savings = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                    (savings, user_id),
                )

            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating targets: {e}")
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
        if acc_type not in FinancialAccountType.list():
            print(f"Invalid account type: {acc_type}")
            return False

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
