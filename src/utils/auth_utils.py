from __future__ import annotations

from typing import Any, Callable, Dict, cast

from controllers.auth_controller import AuthController


class AuthService:
    def __init__(self) -> None:
        self.controller = AuthController()

    def register(self, name: str, email: str, password: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "register", None),
        )
        if direct:
            return direct(email=email, password=password, name=name)
        return {"success": False, "message": "Register handler not found."}

    def login(self, identifier: str, password: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "login", None),
        )
        if direct:
            return direct(identifier=identifier, raw_password=password)
        return {"success": False, "message": "Login handler not found."}

    def verify_email(self, email: str, otp_code: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "verify_email", None),
        )
        if direct:
            return direct(email=email, otp_code=otp_code)
        return {"success": False, "message": "Verify handler not found."}

    def request_password_reset(self, email: str) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "request_password_reset", None),
        )
        if direct:
            return direct(email=email)
        return {"success": False, "message": "Reset request handler not found."}

    def reset_password(
        self, email: str, otp_code: str, new_password: str
    ) -> Dict[str, Any]:
        direct = cast(
            Callable[..., Dict[str, Any]] | None,
            getattr(self.controller, "reset_password", None),
        )
        if direct:
            return direct(email=email, otp_code=otp_code, new_password=new_password)
        return {"success": False, "message": "Reset handler not found."}


auth_service = AuthService()
