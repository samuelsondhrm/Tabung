from __future__ import annotations

import re
from typing import Any, Dict, Optional

from controllers.notification_controller import NotificationManager
from models.auth_model import AuthModel
from models.database import db
from models.user_model import UserModel
from models.profile_model import FinancialAccountType
from utils.password_hasher import PasswordHasher
from controllers.profile_controller import ProfileController
from utils.parse import parse_datetime
from services.email_service import email_service


def send_otp_email(email: str, code: str, purpose: str):
    """Send OTP email using the email service"""
    success = email_service.send_otp_email(email, code, purpose)
    if not success:
        print(f"[EMAIL SERVICE] Failed to send OTP ({purpose}) to {email}")
    return success


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthController:
    def __init__(self) -> None:
        self.auth_model = AuthModel()
        self.password_hasher = PasswordHasher()
        self.user_model = UserModel
        self.notif_manager = NotificationManager()
        self.profile_controller = ProfileController()

    def _is_valid_email(self, email: str) -> bool:
        return bool(_EMAIL_RE.match(email))

    def _find_user_by_identifier(self, identifier: str) -> Optional[UserModel]:
        identifier = identifier.strip()

        if "@" in identifier:
            return self.user_model.find_by_email(identifier)

        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT * FROM users WHERE name = ? LIMIT 1",
                (identifier,),
            )
            row = cursor.fetchone()
        finally:
            conn.close()

        if not row:
            return None

        return UserModel(
            user_id=row[0],
            email=row[1],
            password_hash=row[2],
            name=row[3],
            is_verified=bool(row[4]),
            is_default=bool(row[5]),
            created_at=parse_datetime(row[6]),
            verified_at=parse_datetime(row[7]),
            updated_at=parse_datetime(row[8]),
            last_login_at=parse_datetime(row[9]),
        )

    def register(self, email: str, password: str, name: str) -> Dict[str, Any]:
        if not self._is_valid_email(email):
            return {"success": False, "message": "Please enter a valid email address."}

        if not self.auth_model.is_email_available(email):
            return {"success": False, "message": "This email is already registered."}

        if not self.auth_model.is_name_available(name):
            return {"success": False, "message": "Username is already taken."}

        password_hash = self.password_hasher.hash_password(password)
        user = self.user_model.create(email, password_hash, name)

        if not user:
            return {"success": False, "message": "Failed to create an account."}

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
                "message": "Account created. Please verify your email using the OTP code.",
            }

        return {
            "success": True,
            "message": "Account created, but OTP delivery failed.",
        }

    def verify_email(self, email: str, otp_code: str) -> Dict[str, Any]:
        if not self.auth_model.validate_otp(email, "VERIFY", otp_code):
            return {"success": False, "message": "Invalid or expired OTP code."}

        user = self.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Account not found."}

        self.auth_model.consume_otp(otp_code)
        user.verify()

        return {
            "success": True,
            "message": "Email verified successfully. Your account is ready.",
        }

    def login(self, identifier: str, raw_password: str) -> Dict[str, Any]:
        user = self._find_user_by_identifier(identifier)
        if not user:
            return {"success": False, "message": "Invalid username/email or password."}

        if not user.is_verified:
            return {
                "success": False,
                "message": "Your account is not verified. Please check your email.",
            }

        is_valid = self.password_hasher.verify_password(
            raw_password, user.password_hash
        )
        if not is_valid:
            return {"success": False, "message": "Invalid username/email or password."}

        session_id = self.auth_model.issue_session(user.user_id)
        user.mark_login()

        return {
            "success": True,
            "message": "Login successful.",
            "session_id": session_id,
            "user": user,
        }

    def request_password_reset(self, email: str) -> Dict[str, Any]:
        if not self._is_valid_email(email):
            return {"success": False, "message": "Please enter a valid email address."}

        user = self.user_model.find_by_email(email)
        if not user:
            return {
                "success": False,
                "message": "No account is associated with this email.",
            }

        otp_code = self.auth_model.generate_otp(email, "RESET")
        if otp_code:
            send_otp_email(email, otp_code, "RESET")
            return {
                "success": True,
                "message": "We sent an OTP to your email for password reset.",
            }

        return {"success": False, "message": "Failed to send OTP. Please try again."}

    def reset_password(
        self, email: str, otp_code: str, new_password: str
    ) -> Dict[str, Any]:
        if not self.auth_model.validate_otp(email, "RESET", otp_code):
            return {"success": False, "message": "Invalid or expired OTP code."}

        user = self.user_model.find_by_email(email)
        if not user:
            return {"success": False, "message": "Account not found."}

        new_hash = self.password_hasher.hash_password(new_password)
        ok = user.update_password(new_hash)
        if not ok:
            return {"success": False, "message": "Failed to update password."}

        self.auth_model.consume_otp(otp_code)

        return {"success": True, "message": "Password updated successfully."}
