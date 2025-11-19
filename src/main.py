from controllers.user_controller import UserController
from models.database import db
from controllers.profile_controller import ProfileController


def run_test():
    print("=== MULAI TESTING BACKEND TABUNG ===\n")

    controller = UserController()

    # Data Dummy untuk Test
    test_email = "test@example.com"
    test_password = "passwordSangatRahasia123"
    test_name = "Pengguna Test"

    # --- TEST 1: REGISTRASI USER BARU ---
    print(f"[TEST 1] Mencoba registrasi user: {test_email}")
    reg_data = {"email": test_email, "password": test_password, "name": test_name}

    # Hapus user lama jika ada (untuk keperluan test ulang yang bersih)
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
        return  # Stop test jika registrasi gagal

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


if __name__ == "__main__":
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
