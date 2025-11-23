import sqlite3


class SQLiteDB:
    def __init__(self, db_name: str = "tabung.db") -> None:
        self.db_name = db_name
        self.create_tables()

    def get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_name)

    def create_tables(self) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT,
                is_verified INTEGER DEFAULT 0,
                is_default INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                verified_at DATETIME,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_login_at DATETIME
            )
            """
        )

        # OTP Codes Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS otp_codes (
                code TEXT PRIMARY KEY,
                email TEXT NOT NULL,
                purpose TEXT NOT NULL,
                issued_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME,
                attempts INTEGER DEFAULT 0,
                consumed INTEGER DEFAULT 0
            )
            """
        )

        # Sessions Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                issued_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expired_at DATETIME,
                revoked INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """
        )

        # Profiles Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                user_id TEXT PRIMARY KEY,
                monthly_budget REAL DEFAULT 0,
                target_savings REAL DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """
        )

        # Financial Accounts Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS financial_accounts (
                account_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL, -- 'Bank', 'E-Wallet', 'Cash'
                balance REAL DEFAULT 0,
                account_number TEXT,
                is_default INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """
        )

        # Transactions Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                account_id TEXT NOT NULL,
                category TEXT NOT NULL,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                goal_id TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (account_id) REFERENCES financial_accounts(account_id),
                FOREIGN KEY (goal_id) REFERENCES saving_goals(goal_id)
            )
            """
        )

        # Alerts Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                alert_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                message TEXT NOT NULL,
                trigger_condition TEXT,
                triggered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """
        )

        # Notification Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
                notif_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                message TEXT NOT NULL,
                schedule DATETIME NOT NULL,
                category TEXT,
                is_sent INTEGER DEFAULT 0, -- 0: Pending, 1: Sent/Read
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """
        )

        # Category Budget
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS category_budgets (
                budget_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                category TEXT NOT NULL, -- e.g., 'Food', 'Transport'
                limit_amount REAL NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                UNIQUE(user_id, category) -- Satu kategori cuma punya 1 budget
            )
        """
        )

        # Saving Goals
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS saving_goals (
                goal_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                image_path TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """
        )

        conn.commit()
        conn.close()


db = SQLiteDB()
