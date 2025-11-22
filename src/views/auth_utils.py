from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, Dict, cast

from controllers.auth_controller import AuthController, send_otp_email
from controllers.user_controller import UserController
from models.database import db


class AuthService:
    """
    Small façade to keep the UI views clean.
    It tries to call AuthController methods directly, but gracefully falls back to
    manual logic when the controller only exposes the underlying dependencies.
    """

    def __init__(self) -> None:
        self.controller = AuthController()
        self.user_controller = UserController()

    def register(self, name: str, email: str, password: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "register", None),
        )
        if direct:
            return direct(email=email, password=password, name=name)

        password_hash = self.controller.password_hasher.hash_password(password)
        user = self.controller.user_model.create(email, password_hash, name)
        if not user:
            return {"success": False, "message": "Gagal membuat akun baru."}
        otp_code = self.controller.auth_model.generate_otp(email, "VERIFY")
        if otp_code:
            send_otp_email(email, otp_code, "VERIFY")
        return {
            "success": True,
            "message": "Akun berhasil dibuat. Silakan cek email untuk kode OTP.",
            "user": user,
        }

    def login(self, email: str, password: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "login", None),
        )
        if direct:
            return direct(email=email, raw_password=password)

        user = self.controller.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Email atau password salah."}
        if not user.is_verified:
            return {"success": False, "message": "Akun belum diverifikasi."}

        if not self.controller.password_hasher.verify_password(
            password, user.password_hash
        ):
            return {"success": False, "message": "Email atau password salah."}

        session_id = self.controller.auth_model.issue_session(user.user_id)
        user.mark_login()
        return {
            "success": True,
            "message": "Login berhasil.",
            "user": user,
            "session_id": session_id,
        }

    def verify_email(self, email: str, otp_code: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "verify_email", None),
        )
        if direct:
            return direct(email=email, otp_code=otp_code)

        if not self.controller.auth_model.validate_otp(email, "VERIFY", otp_code):
            return {"success": False, "message": "Kode OTP salah atau kedaluwarsa."}

        user = self.controller.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Akun tidak ditemukan."}

        self.controller.auth_model.consume_otp(otp_code)
        conn = db.get_connection()
        try:
            conn.execute(
                """
                UPDATE users
                SET is_verified = 1, verified_at = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (datetime.now(), datetime.now(), user.user_id),
            )
            conn.commit()
        finally:
            conn.close()

        return {"success": True, "message": "Email berhasil diverifikasi."}


auth_service = AuthService()
