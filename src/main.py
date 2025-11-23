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
from views import theme
from views.dashboard_view import build_dashboard_view
from views.login_view import build_login_view
from views.otp_verification_view import build_otp_view
from views.registration_view import build_registration_view
from views.reports_view import build_reports_view
from views.transactions_view import build_transactions_view


def run_test():
    print("=== MULAI TESTING BACKEND TABUNG ===\n")
    controller = UserController()
    test_email = "test_final@example.com"
    test_password = "password123"
    test_name = "Tester Final"

    conn = db.get_connection()
    conn.execute("DELETE FROM users WHERE email = ?", (test_email,))
    conn.commit()
    conn.close()

    print(f"[TEST 1] Mencoba registrasi user: {test_email}")
    reg_data = {"email": test_email, "password": test_password, "name": test_name}
    result_reg = controller.register_user(reg_data)

    if result_reg["success"]:
        print("Registrasi Berhasil!")
        current_user_id = result_reg["data"].user_id
        conn = db.get_connection()
        conn.execute(
            "UPDATE users SET is_verified=1 WHERE user_id=?", (current_user_id,)
        )
        conn.commit()
        conn.close()
    else:
        print(f"Registrasi Gagal: {result_reg['message']}")
        return

    print("-" * 30)
    print("[TEST 6] Setup Profil Keuangan")
    profile_ctrl = ProfileController()
    profile_ctrl.set_monthly_budget(current_user_id, 10000000.0)
    profile_ctrl.set_savings_goal(current_user_id, 50000000.0)

    print("   > Menambah Akun Bank Jago")
    acc_data = {
        "name": "Bank Jago",
        "type": FinancialAccountType.BANK_TRANSFER,
        "balance": 50000000,
        "account_number": "1234567890",
    }
    res_acc = profile_ctrl.add_financial_account(current_user_id, acc_data)
    print(f"     Result: {res_acc['message']}")

    print("-" * 30)
    print("[TEST 7] Menambah Transaksi Dummy")
    tx_ctrl = TransactionController()
    user_accounts = tx_ctrl.get_user_accounts(current_user_id)
    acc_id = user_accounts[0]["account_id"]

    print("   > Menambah Income (Gaji)...")
    tx_ctrl.add_transaction(
        current_user_id,
        "Income",
        "15000000",
        TransactionCategory.SALARY,
        acc_id,
        datetime.now().strftime("%Y-%m-%d"),
        "09:00",
        "Gaji Bulanan",
    )

    print("   > Menambah Expense (Makan & Belanja)...")
    tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "50000",
        TransactionCategory.FOOD,
        acc_id,
        datetime.now().strftime("%Y-%m-%d"),
        "12:00",
        "Makan Siang",
    )
    tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "250000",
        TransactionCategory.SHOPPING,
        acc_id,
        datetime.now().strftime("%Y-%m-%d"),
        "18:00",
        "Baju Baru",
    )

    report_ctrl = ReportController()
    res_report = report_ctrl.view_summary(current_user_id)
    if res_report["success"]:
        stats = res_report["data"]["statistics"]
        print(f"     [REPORT CHECK] Total Expense: {stats['total_expense']}")

    print("-" * 30)
    print("[TEST 8] Testing Alert (Anti-Spam & Threshold)")

    res_tx2 = tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "9000000",
        TransactionCategory.BILLS,
        acc_id,
        "2025-11-25",
        "12:00",
        "Bayar Cicilan Mobil",
    )
    alert_info = res_tx2.get("alert")
    if alert_info and alert_info.get("alert_triggered"):
        print(f"     [BENAR] Alert Terpicu! -> {alert_info['message']}")
    else:
        print("     [SALAH] Alert TIDAK muncul.")

    print("-" * 30)
    print("Done. Jalankan mode UI: python src/main.py --ui")


def uc03_test_app(page: ft.Page):
    page.title = "Tabung • Demo"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.CREAM
    page.scroll = ft.ScrollMode.AUTO
    page.update()

    def _build_view_for(route: str) -> ft.View:
        user_id = page.session.get("user_id")
        if route in ("/", "/login"):
            return build_login_view(page)
        if route == "/register":
            return build_registration_view(page)
        if route == "/otp":
            return build_otp_view(page, page.session.get("pending_email"))
        if not user_id:
            page.go("/")
            return build_login_view(page)
        if route == "/dashboard":
            return build_dashboard_view(page, user_id)
        if route == "/transactions":
            return build_transactions_view(page, user_id)
        if route == "/reports":
            return build_reports_view(page, user_id)
        page.go("/")
        return build_login_view(page)

    def route_change(e: ft.RouteChangeEvent):
        page.views.clear()
        page.views.append(_build_view_for(e.route))
        page.update()

    page.on_route_change = route_change
    page.go("/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ui", action="store_true", help="Run GUI mode")
    args = parser.parse_args()
    if args.ui:
        ft.app(target=uc03_test_app)
    else:
        run_test()
