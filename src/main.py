from __future__ import annotations
import argparse
from datetime import datetime
import flet as ft

from controllers.profile_controller import ProfileController
from controllers.report_controller import ReportController
from controllers.transaction_controller import TransactionController
from controllers.user_controller import UserController
from models.database import db
from models.profile_model import FinancialAccountType
from models.transaction_model import TransactionCategory
from models.goal_budget_model import (
    GoalBudgetModel,
)  # Import ini penting untuk testing setup
from views import theme
from views.dashboard_view import build_dashboard_view
from views.login_view import build_login_view
from views.otp_verification_view import build_otp_view
from views.profile_view import build_profile_view
from views.registration_view import build_registration_view
from views.reports_view import build_reports_view
from views.transactions_view import build_transactions_view
from views.terms_privacy_view import build_terms_privacy_view
from views.forgot_password_view import build_forgot_password_view
from views.reset_password_view import build_reset_password_view


def run_test():
    print("=== MULAI TESTING BACKEND TABUNG ===\n")
    controller = UserController()
    test_email = "test_final@example.com"
    test_password = "password123"
    test_name = "Tester Final"

    # 1. Reset DB
    conn = db.get_connection()
    conn.execute("DELETE FROM users WHERE email = ?", (test_email,))
    conn.commit()
    conn.close()

    # 2. Register
    print(f"[TEST 1] Registrasi user: {test_email}")
    result_reg = controller.register_user(
        {"email": test_email, "password": test_password, "name": test_name}
    )

    if result_reg["success"]:
        user_obj = result_reg["data"]
        current_user_id = user_obj.user_id
        # Bypass verify
        conn = db.get_connection()
        conn.execute(
            "UPDATE users SET is_verified=1 WHERE user_id=?", (current_user_id,)
        )
        conn.commit()
        conn.close()
        print("Registrasi Sukses & Verified.")
    else:
        print(f"Gagal: {result_reg['message']}")
        return

    print("-" * 30)
    print("[TEST 2] Setup Profil & Akun")
    profile_ctrl = ProfileController()

    # Add Financial Account
    acc_data = {
        "name": "Bank Jago",
        "type": FinancialAccountType.BANK_TRANSFER,
        "balance": 50000000,
        "account_number": "123",
    }
    profile_ctrl.add_financial_account(current_user_id, acc_data)

    # SETUP DATA UNTUK REPORTS (Multi-Budget & Goals)
    print("[TEST 3] Menambahkan Category Budget & Saving Goals")
    # Tambah Budget Kategori
    GoalBudgetModel.set_category_budget(current_user_id, "Food", 2000000)
    GoalBudgetModel.set_category_budget(current_user_id, "Transport", 500000)

    # Tambah Saving Goal
    GoalBudgetModel.add_goal(current_user_id, "iPhone 15", 15000000)

    print("Budget 'Food' & Goal 'iPhone 15' berhasil ditambahkan.")

    print("-" * 30)
    print("[TEST 4] Transaksi")
    tx_ctrl = TransactionController()
    user_accounts = tx_ctrl.get_user_accounts(current_user_id)
    acc_id = user_accounts[0]["account_id"]

    # Transaksi Expense (Makan)
    tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "50000",
        TransactionCategory.FOOD,
        acc_id,
        datetime.now().strftime("%Y-%m-%d"),
        "12:00",
        "Nasi Padang",
    )

    # Transaksi Saving (Ke Goal iPhone)
    goals = GoalBudgetModel.get_goals(current_user_id)
    if goals:
        iphone_goal_id = goals[0].goal_id
        print(f"   > Menabung ke Goal: {goals[0].name}")
        tx_ctrl.add_transaction(
            current_user_id,
            "Expense",
            "500000",
            TransactionCategory.SAVINGS,
            acc_id,
            datetime.now().strftime("%Y-%m-%d"),
            "12:00",
            "Tabungan Bulan Ini",
            goal_id=iphone_goal_id,
        )

    # Cek Report
    report_ctrl = ReportController()
    res = report_ctrl.view_summary(current_user_id)
    if res["success"]:
        print("Report berhasil digenerate.")
        print(f"Total Expense: {res['data']['statistics']['total_expense']}")

    print("-" * 30)
    print("Testing Selesai. Jalankan UI: python src/main.py --ui")


def run_app(page: ft.Page):
    # ... (Theme & Font Setup) ...
    page.title = "Tabung • Demo"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.CREAM
    page.scroll = ft.ScrollMode.AUTO
    page.update()

    def check_auto_login():
        if page.client_storage.contains_key("remember_me"):
            remember_me = page.client_storage.get("remember_me")
            if remember_me:
                user_id = page.client_storage.get("user_id")
                user_email = page.client_storage.get("user_email")
                session_id = page.client_storage.get("session_id")

                if user_id and user_email and session_id:
                    # Restore session
                    page.session.set("user_id", user_id)
                    page.session.set("user_email", user_email)
                    page.session.set("session_id", session_id)
                    return True
        return False

    def _build_view_for(route: str) -> ft.View:
        user_id = page.session.get("user_id")
        if route in ("/", "/login"):
            return build_login_view(page)
        if route == "/register":
            return build_registration_view(page)
        if route == "/otp":
            return build_otp_view(page, page.session.get("pending_email"))
        if route == "/terms":
            return build_terms_privacy_view(page)
        if route == "/forgot":
            return build_forgot_password_view(page)
        if route == "/reset":
            return build_reset_password_view(page)

        if not user_id:
            page.go("/")
            return build_login_view(page)

        if route == "/dashboard":
            return build_dashboard_view(page, user_id)
        if route == "/transactions":
            return build_transactions_view(page, user_id)
        if route == "/reports":
            return build_reports_view(page, user_id)
        if route == "/profile":
            return build_profile_view(page, user_id)

        page.go("/")
        return build_login_view(page)

    def route_change(e: ft.RouteChangeEvent):
        page.views.clear()
        page.views.append(_build_view_for(e.route))
        page.update()

    page.on_route_change = route_change

    # Check for auto-login and redirect to dashboard if logged in
    if check_auto_login():
        page.go("/dashboard")
    else:
        page.go("/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ui", action="store_true", help="Run GUI mode")
    args = parser.parse_args()

    if args.ui:
        ft.app(target=run_app)
    else:
        run_test()
