from __future__ import annotations

import argparse
from datetime import datetime, timedelta

import flet as ft

from controllers.profile_controller import ProfileController
from controllers.report_controller import ReportController
from controllers.transaction_controller import TransactionController
from controllers.user_controller import UserController
from controllers.alert_controller import AlertController
from models.database import db
from views import theme
from views.dashboard_view import build_dashboard_view
from views.login_view import build_login_view
from views.otp_verification_view import build_otp_view
from views.registration_view import build_registration_view
from views.reports_view import build_reports_view
from views.transactions_view import build_transactions_view
from views.terms_privacy_view import build_terms_privacy_view
from views.forgot_password_view import build_forgot_password_view
from views.reset_password_view import build_reset_password_view


def run_test():
    print("=== MULAI TESTING BACKEND TABUNG ===\n")

    controller = UserController()

    test_email = "test@example.com"
    test_password = "passwordSangatRahasia123"
    test_name = "Pengguna Test"

    # --- TEST 1: REGISTRASI USER BARU ---
    print(f"[TEST 1] Mencoba registrasi user: {test_email}")
    reg_data = {"email": test_email, "password": test_password, "name": test_name}

    conn = db.get_connection()
    conn.execute("DELETE FROM users WHERE email = ?", (test_email,))
    conn.commit()
    conn.close()

    result_reg = controller.register_user(reg_data)

    if result_reg["success"]:
        print("Registrasi Berhasil!")
        user_obj = result_reg["data"]
        print(
            f"   Info User: ID={user_obj.user_id}, Hash={user_obj.password_hash[:10]}..."
        )
    else:
        print(f"Registrasi Gagal: {result_reg['message']}")
        return

    print("-" * 30)

    # --- TEST 2: LOGIN (Password Benar) ---
    print("[TEST 2] Mencoba Login dengan password BENAR")
    result_login = controller.login(test_email, test_password)

    if result_login["success"]:
        print("Login Berhasil!")
        print(f"   Last Login Updated: {result_login['data'].last_login_at}")
    else:
        print(f"Login Gagal: {result_login['message']}")

    print("-" * 30)

    # --- TEST 3: LOGIN (Password Salah) ---
    print("[TEST 3] Mencoba Login dengan password SALAH")
    result_login_fail = controller.login(test_email, "passwordNgawur")

    if not result_login_fail["success"]:
        print(
            f"Sistem menolak password salah dengan benar. Pesan: {result_login_fail['message']}"
        )
    else:
        print("BAHAYA: Login berhasil padahal password salah!")

    print("-" * 30)

    # --- TEST 4: GANTI PASSWORD ---
    print("[TEST 4] Mencoba Ganti Password")
    new_password = "passwordBaruYangLebihAman456"

    # Skenario: Ganti password lama (test_password) ke baru (new_password)
    result_change = controller.change_password(test_email, test_password, new_password)

    if result_change["success"]:
        print("Password berhasil diubah!")
    else:
        print(f"Gagal ubah password: {result_change['message']}")

    print("-" * 30)

    # --- TEST 5: LOGIN ULANG (Dengan Password Baru) ---
    print("[TEST 5] Verifikasi Login dengan Password BARU")
    result_relogin = controller.login(test_email, new_password)

    if result_relogin["success"]:
        print("Login dengan password baru SUKSES!")
        # Verifikasi password lama sudah tidak bisa dipakai
        if not controller.login(test_email, test_password)["success"]:
            print("Password lama sudah tidak valid.")
    else:
        print("Gagal login dengan password baru.")

    print("-" * 30)
    # --- TEST 6: MANAJEMEN PROFIL (USE CASE 2) ---
    print("[TEST 6] Testing Use Case 2: Membuat Profil Keuangan")

    # Pastikan kita punya user yang login (dari test sebelumnya)
    # Kita ambil user object dari hasil registrasi atau login sebelumnya
    if "user_obj" in locals():
        current_user_id = user_obj.user_id
    else:
        # Fallback jika variabel user_obj tidak tersimpan (misal karena komen kode)
        # Harusnya user_obj ada dari Test 1
        print("User ID tidak ditemukan dari test sebelumnya, skip Test 6.")
        return

    profile_ctrl = ProfileController()

    # 6.1 Set Target Tabungan
    print("   > Set Target Tabungan ke Rp 10.000.000")
    res_target = profile_ctrl.set_savings_target(current_user_id, 10000000.0)
    print(f"     Result: {res_target['message']}")

    # 6.2 Tambah Akun Bank
    print("   > Menambah Akun Bank BCA")
    acc_data = {
        "name": "BCA Utama",
        "type": "Bank",
        "balance": 5000000,
        "account_number": "1234567890",
    }
    res_acc = profile_ctrl.add_financial_account(current_user_id, acc_data)
    print(f"     Result: {res_acc['message']}")

    # 6.3 Tambah Kategori
    print("   > Menambah Kategori 'Jajan Kopi' (Expense)")
    res_cat = profile_ctrl.add_custom_category(current_user_id, "Jajan Kopi", "Expense")
    print(f"     Result: {res_cat['message']}")

    # 6.4 Lihat Profil Lengkap
    print("   > Mengambil Data Profil Lengkap")
    res_profile = profile_ctrl.get_profile_data(current_user_id)
    if res_profile["success"]:
        data = res_profile["data"]
        print(f"     [DATA] Target: {data.target_savings}")
        print(
            f"     [DATA] Akun ({len(data.accounts)}): {[a.name for a in data.accounts]}"
        )
        print(
            f"     [DATA] Kategori ({len(data.categories)}): {[c.name for c in data.categories]}"
        )
    else:
        print(f"     Gagal: {res_profile['message']}")

    print("-" * 30)
    # --- TEST 7: REKAPITULASI KEUANGAN (USE CASE 4) ---
    print("[TEST 7] Testing Use Case 4: Melihat Rekapitulasi (Report)")

    tx_ctrl = TransactionController()

    # [FIX] Inisialisasi variabel agar Pyright tidak error (possibly unbound)
    acc_id = None
    inc_cat_id = None
    exp_cat_id = None

    # 1. AMBIL ID YANG VALID TERLEBIH DAHULU
    user_accounts = tx_ctrl.get_user_accounts(current_user_id)
    profile_ctrl.add_custom_category(current_user_id, "Gaji Utama", "Income")
    user_income_cats = tx_ctrl.get_user_categories(current_user_id, "Income")
    user_expense_cats = tx_ctrl.get_user_categories(current_user_id, "Expense")

    if user_accounts and user_income_cats and user_expense_cats:
        acc_id = user_accounts[0]["account_id"]
        inc_cat_id = user_income_cats[0]["category_id"]
        exp_cat_id = user_expense_cats[0]["category_id"]

        # 2. INPUT INCOME (Perbaiki Tanggal & ID)
        print("   > Menambah Income (Gaji)...")
        tx_ctrl.add_transaction(
            user_id=current_user_id,
            tx_type="Income",
            amount_str="15000000",
            category_id=inc_cat_id,
            account_id=acc_id,
            date_str="2025-11-01",
            time_str="09:00",
            note="Gaji November",
        )

        # 3. INPUT EXPENSES
        print("   > Menambah Expense (Jajan)...")
        tx_ctrl.add_transaction(
            current_user_id,
            "Expense",
            "50000",
            exp_cat_id,
            acc_id,
            "2025-11-20",
            "12:00",
            "Makan Siang",
        )
        tx_ctrl.add_transaction(
            current_user_id,
            "Expense",
            "25000",
            exp_cat_id,
            acc_id,
            "2025-11-21",
            "18:00",
            "Makan Malam",
        )

    # --- MULAI TEST REPORT ---
    report_ctrl = ReportController()

    print("   > Mengambil Laporan (Bulan Ini)")
    res_report = report_ctrl.view_summary(current_user_id)

    if res_report["success"]:
        data = res_report["data"]
        stats = data["statistics"]
        savings = data["savings_goal"]

        print(f"     [STATS] Income : Rp {stats['total_income']:,.2f}")
        print(f"     [STATS] Expense: Rp {stats['total_expense']:,.2f}")
        print(f"     [STATS] Net    : Rp {stats['net_balance']:,.2f}")
        print(f"     [SAVINGS] Target : Rp {savings['target']:,.2f}")
        print(
            f"     [SAVINGS] Progress: {savings['progress_percent']}% ({savings['status']})"
        )

        print(f"     [CHARTS] Dist. Expense: {data['charts']['expense_by_category']}")
    else:
        print(f"     Gagal: {res_report['message']}")

    print("-" * 30)

    # --- TEST 8: PERINGATAN ANGGARAN (USE CASE 6) ---
    print("[TEST 8] Testing Use Case 6: Peringatan Anggaran (Alert System)")

    tx_ctrl = TransactionController()
    alert_ctrl = AlertController()

    # Ambil ID Akun dan Kategori yang baru dibuat
    user_accounts = tx_ctrl.get_user_accounts(current_user_id)
    user_cats = tx_ctrl.get_user_categories(current_user_id, "Expense")

    if not user_accounts or not user_cats:
        print("Gagal setup akun/kategori. Skip Test 8.")
        return

    acc_id = user_accounts[0]["account_id"]
    cat_id = user_cats[0]["category_id"]

    # 8.1 Transaksi Aman (Di bawah 80%)
    print("   > 8.1 Input Transaksi Rp 5.000.000 (50% Budget)...")
    res_tx1 = tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "5000000",
        cat_id,
        acc_id,
        "2025-11-25",
        "10:00",
        "Beli Laptop",
    )

    # Cek Alert dari respons transaksi
    alert_info1 = res_tx1.get("alert")
    if alert_info1:
        print(
            f"     [SALAH] Alert muncul padahal belum limit! -> {alert_info1['message']}"
        )
    else:
        print("     [BENAR] Tidak ada alert (Total Expense 5jt < 8jt).")

    # 8.2 Transaksi Pemicu Alert (Menembus 80%)
    print("\n   > 8.2 Input Transaksi Rp 4.000.000 (Total jadi 9jt / 90%)...")
    db_alerts = []

    res_tx2 = tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "4000000",
        cat_id,
        acc_id,
        "2025-11-25",
        "12:00",
        "Beli HP",
    )

    # Cek Alert
    alert_info2 = res_tx2.get("alert")
    if alert_info2 and alert_info2.get("alert_triggered"):
        print(f"     [BENAR] Alert Terpicu! -> {alert_info2['message']}")

        # Verifikasi Data di Database
        db_alerts = alert_ctrl.get_user_alerts(current_user_id)["data"]
        print(f"     [DB CHECK] Jumlah alert tersimpan di database: {len(db_alerts)}")
        if len(db_alerts) > 0:
            print(f"     [DB DATA] Pesan terakhir: {db_alerts[0].message}")
    else:
        print("     [SALAH] Alert TIDAK muncul padahal sudah over budget!")

    # 8.3 Test Spam Prevention (Transaksi lagi di kondisi over budget)
    print("\n   > 8.3 Input Transaksi Lagi Rp 100.000 (Cek Anti-Spam)...")
    res_tx3 = tx_ctrl.add_transaction(
        current_user_id,
        "Expense",
        "100000",
        cat_id,
        acc_id,
        "2025-11-25",
        "13:00",
        "Makan Siang",
    )

    alert_info3 = res_tx3.get("alert")
    if alert_info3 and alert_info3.get("alert_triggered"):
        print(f"     [INFO] UI tetap mendapat sinyal alert: {alert_info3['message']}")

        # Cek DB: Harusnya jumlah alert TIDAK bertambah (tetap 1 untuk bulan ini)
        db_alerts_new = alert_ctrl.get_user_alerts(current_user_id)["data"]
        print(
            f"     [DB CHECK] Jumlah alert di database sekarang: {len(db_alerts_new)}"
        )

        if len(db_alerts_new) == len(db_alerts):
            print("     [BENAR] Sistem berhasil mencegah spam (duplikat) di database.")
        else:
            print("     [WARNING] Sistem membuat duplikat alert di database.")

    print("-" * 30)
    # --- TEST 8: NOTIFIKASI (USE CASE 5) ---
    print("[TEST 8] Testing Use Case 5: Notification Manager")

    try:
        from controllers.notification_controller import NotificationManager
        from models.notification_model import Notification

        notif_manager = NotificationManager()

        # 9.1 Set Reminder
        now = datetime.now()
        past_time = (now - timedelta(minutes=1)).strftime("%H:%M")  # 1 menit yang lalu

        print(f"   > Set Daily Reminder (Simulasi waktu lewat: {past_time})...")
        res_notif = notif_manager.set_daily_reminder(current_user_id, "23:59")
        print(f"     Result: {res_notif['message']}")

        # 9.2 Manual Insert untuk Test Trigger
        print("   > Menyuntikkan notifikasi dummy yang 'jatuh tempo'...")
        expired_schedule = datetime.now() - timedelta(minutes=5)
        Notification.create(
            current_user_id,
            "Cek budget makan siang!",
            expired_schedule,
            "Budget Alert",
        )

        # 9.3 Trigger Reminder
        print("   > Memicu Trigger Reminder...")
        active_notifs = notif_manager.trigger_reminders(current_user_id)

        if active_notifs:
            print(f"     [SUCCESS] Diterima {len(active_notifs)} notifikasi:")
            for n in active_notifs:
                print(f"       - [{n['category']} @ {n['time']}] {n['message']}")
        else:
            print("     [INFO] Tidak ada notifikasi yang perlu dikirim saat ini.")

    except ImportError:
        print(
            "     [SKIP] File notification_controller.py atau notification_model.py belum dibuat."
        )

        print("HAI KEFAS")


def run_app(page: ft.Page):
    page.fonts = {
        "Alexandria": "font/Alexandria.ttf",
    }
    page.theme = ft.Theme(font_family="Alexandria")
    page.title = "Tabung: Tracker Budget dan Keuangan"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.CREAM
    page.scroll = ft.ScrollMode.AUTO
    page.update()

    remembered_uid = page.client_storage.get("remember_user_id")
    remembered_sid = page.client_storage.get("remember_session_id")
    if remembered_uid and remembered_sid and not page.session.get("user_id"):
        # Auto-login: inject ke session
        page.session.set("user_id", remembered_uid)
        page.session.set("session_id", remembered_sid)

    def _build_view_for(route: str) -> ft.View:
        user_id = page.session.get("user_id")
        # Public routes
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

        # Protected routes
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
        raw_route = e.route or "/"
        route = raw_route.split("?", 1)[0]

        view = _build_view_for(route)
        page.views.clear()
        page.views.append(view)
        page.update()

    def view_pop(_):
        if page.views:
            page.views.pop()
        top_route = page.views[-1].route if page.views else None
        target: str = top_route or "/"
        page.go(target)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    initial_route = page.route if page.route else "/"
    page.go(initial_route)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Tabung entrypoint. Use --ui to run the Flet demo app (UC03)."
    )
    parser.add_argument(
        "--ui",
        action="store_true",
        help="Jalankan Flet UI demo (ft.app target=uc03_test_app).",
    )
    args = parser.parse_args()

    if args.ui:
        ft.app(target=run_app)
    else:
        try:
            run_test()
        except ImportError as e:
            print(
                "Error Import: Pastikan Anda menjalankan script dari root folder project."
            )
            print(f"Detail: {e}")
            print("Contoh command: python src/main.py")
        except Exception as e:
            print(f"Terjadi Error Tak Terduga: {e}")
