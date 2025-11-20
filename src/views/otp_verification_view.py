from __future__ import annotations

import flet as ft

from views import theme
from views.auth_utils import auth_service


def build_otp_view(page: ft.Page, email: str | None) -> ft.View:
    if not email:
        email = page.session.get("pending_email")

    otp_field = ft.TextField(
        label="Verification Code",
        hint_text="Masukkan kode OTP 6 digit",
        max_length=6,
        bgcolor="white",
        border_radius=theme.RADIUS,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    info_label = ft.Text(
        f"Kode OTP akan dikirimkan ke {email}"
        if email
        else "Masukkan email yang terdaftar.",
        color=theme.TEXT_DARK,
    )
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def verify(_):
        code = (otp_field.value or "").strip()
        if not email:
            error_text.value = "Tidak ada email yang diverifikasi."
            page.update()
            return
        if len(code) != 6:
            error_text.value = "OTP harus terdiri dari 6 digit."
            page.update()
            return
        result = auth_service.verify_email(email, code)
        if not result.get("success"):
            error_text.value = result.get("message", "Verifikasi gagal.")
            page.update()
            return
        page.snack_bar = ft.SnackBar(
            ft.Text("Verifikasi berhasil. Silakan login."), bgcolor=theme.PRIMARY_GREEN
        )
        page.snack_bar.open = True
        page.session.remove("pending_email")
        page.go("/")

    content = ft.Container(
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        padding=40,
        content=ft.Column(
            [
                ft.Text(
                    "Verify your email",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                info_label,
                otp_field,
                ft.ElevatedButton(
                    "VERIFY",
                    bgcolor=theme.PRIMARY_GREEN,
                    color="white",
                    height=48,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                    ),
                    on_click=verify,
                ),
                error_text,
                ft.TextButton("Kembali ke Login", on_click=lambda _: page.go("/")),
            ],
            spacing=20,
        ),
    )

    return ft.View(
        route="/otp",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, content=content)],
    )
