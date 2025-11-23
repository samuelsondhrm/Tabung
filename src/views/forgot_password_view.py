from __future__ import annotations

import re
import flet as ft

from views import theme
from utils.auth_utils import auth_service


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def build_forgot_password_view(page: ft.Page) -> ft.View:
    email_field = ft.TextField(
        label="Registered Email",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def send_otp(_):
        email = (email_field.value or "").strip()
        if not email:
            error_text.value = "Please enter your registered email."
            page.update()
            return
        if not _EMAIL_RE.match(email):
            error_text.value = "Please enter a valid email address."
            page.update()
            return

        res = auth_service.request_password_reset(email)
        if not res.get("success"):
            error_text.value = res.get("message", "Failed to send OTP.")
            page.update()
            return

        page.session.set("reset_email", email)
        error_text.value = ""
        page.go("/reset")

    body = ft.Container(
        padding=40,
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        expand=True,
        content=ft.Column(
            [
                ft.Text(
                    "Forgot Password",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                ft.Text(
                    "Enter your registered email and we will send an OTP.",
                    color=theme.TEXT_DARK,
                ),
                email_field,
                ft.ElevatedButton(
                    "SEND OTP",
                    bgcolor=theme.PRIMARY_GREEN,
                    color="white",
                    on_click=send_otp,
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
        route="/forgot",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, expand=True, content=body)],
    )
