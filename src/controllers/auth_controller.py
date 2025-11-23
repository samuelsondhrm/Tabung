from typing import Any, Dict

from models.auth_model import AuthModel
from models.user_model import UserModel
from models.profile_model import FinancialAccountType
from utils.password_hasher import PasswordHasher
from controllers.notification_controller import NotificationManager
from controllers.profile_controller import ProfileController


# Dummy email service sender
def send_otp_email(email: str, code: str, purpose: str):
    print(f"[EMAIL SERVICE] Mengirim OTP ({purpose}) ke {email}: {code}")


class AuthController:
    def __init__(self) -> None:
        self.auth_model = AuthModel()
        self.password_hasher = PasswordHasher()
        self.user_model = UserModel
        self.notif_manager = NotificationManager()
        self.profile_controller = ProfileController()

    def register(self, email: str, password: str, name: str) -> Dict[str, Any]:
        if not self.auth_model.is_email_available(email):
            return {"success": False, "message": "Email sudah terdaftar."}

        password_hash = self.password_hasher.hash_password(password)
        user = self.user_model.create(email, password_hash, name)

        if not user:
            return {"success": False, "message": "Gagal membuat akun."}

        self.profile_controller.add_financial_account(
            user.user_id,
            {"name": "Dompet Tunai", "type": FinancialAccountType.CASH, "balance": 0},
        )

        otp_code = self.auth_model.generate_otp(email, "VERIFY")
        if otp_code:
            send_otp_email(email, otp_code, "VERIFY")
            self.notif_manager.set_daily_reminder(user.user_id, "20:00")
            return {
                "success": True,
                "message": "Akun berhasil dibuat. Silakan verifikasi email Anda.",
            }

        return {
            "success": True,
            "message": "Akun berhasil dibuat, tetapi gagal mengirim OTP.",
        }

    def verify_email(self, email: str, otp_code: str) -> Dict[str, Any]:
        if not self.auth_model.validate_otp(email, "VERIFY", otp_code):
            return {"success": False, "message": "Kode OTP salah atau kedaluwarsa."}

        user = self.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Akun tidak ditemukan."}

        self.auth_model.consume_otp(otp_code)
        user.verify()

        return {
            "success": True,
            "message": "Verifikasi email berhasil! Akun siap digunakan.",
        }

    def login(self, email: str, raw_password: str) -> Dict[str, Any]:
        user = self.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Email atau password salah."}

        if not user.is_verified:
            return {
                "success": False,
                "message": "Akun belum diverifikasi. Silakan cek email.",
            }

        is_valid = self.password_hasher.verify_password(
            raw_password, user.password_hash
        )

        if not is_valid:
            return {"success": False, "message": "Email atau password salah."}

        session_id = self.auth_model.issue_session(user.user_id)
        user.mark_login()

        return {
            "success": True,
            "message": "Login berhasil.",
            "session_id": session_id,
            "user": user,
        }
