from __future__ import annotations

import flet as ft

from views import theme
from utils.auth_utils import auth_service


def build_reset_password_view(page: ft.Page) -> ft.View:
    email = page.session.get("reset_email") or ""

    otp_field = ft.TextField(
        label="OTP Code",
        prefix_icon=ft.icons.KEY_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
        max_length=6,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    new_pw_field = ft.TextField(
        label="New Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    confirm_pw_field = ft.TextField(
        label="Confirm New Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def do_reset(_):
        otp = (otp_field.value or "").strip()
        pw = new_pw_field.value or ""
        cpw = confirm_pw_field.value or ""

        if not email:
            error_text.value = "Reset session expired. Please request OTP again."
            page.update()
            return
        if not otp or not pw or not cpw:
            error_text.value = "Please complete all fields."
            page.update()
            return
        if len(otp) != 6 or not otp.isdigit():
            error_text.value = "OTP must be 6 digits."
            page.update()
            return
        if pw != cpw:
            error_text.value = "Confirm password does not match."
            page.update()
            return

        res = auth_service.reset_password(email, otp, pw)
        if not res.get("success"):
            error_text.value = res.get("message", "Password reset failed.")
            page.update()
            return

        error_text.value = ""
        page.session.remove("reset_email")
        page.go("/")

    body = ft.Container(
        padding=40,
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        expand=True,
        content=ft.Column(
            [
                ft.Text(
                    "Reset Password",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                ft.Text("Enter the OTP sent to your email.", color=theme.TEXT_DARK),
                otp_field,
                new_pw_field,
                confirm_pw_field,
                ft.ElevatedButton(
                    "UPDATE PASSWORD",
                    bgcolor=theme.PRIMARY_GREEN,
                    color="white",
                    on_click=do_reset,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                    ),
                ),
                error_text,
                ft.TextButton("Back to login", on_click=lambda _: page.go("/")),
            ],
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    return ft.View(
        route="/reset",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, expand=True, content=body)],
    )
