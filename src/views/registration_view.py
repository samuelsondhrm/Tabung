from __future__ import annotations

import flet as ft

from views import theme
from views.auth_utils import auth_service
from views.login_view import _auth_hero


def build_registration_view(page: ft.Page) -> ft.View:
    name_field = ft.TextField(
        label="Username",
        prefix_icon=ft.icons.PERSON_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    email_field = ft.TextField(
        label="Email Address",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    password_field = ft.TextField(
        label="Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    terms_checkbox = ft.Checkbox(label="By signing up, I agree to the Terms & Privacy.")
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def do_register(_):
        name = (name_field.value or "").strip()
        email = (email_field.value or "").strip()
        password = password_field.value or ""
        if not name or not email or not password:
            error_text.value = "Mohon lengkapi semua kolom."
            page.update()
            return
        if not terms_checkbox.value:
            error_text.value = "Centang Terms & Privacy terlebih dahulu."
            page.update()
            return
        result = auth_service.register(name=name, email=email, password=password)
        if not result.get("success"):
            error_text.value = result.get("message", "Registrasi gagal.")
            page.update()
            return
        error_text.value = ""
        page.session.set("pending_email", email)
        page.go("/otp")

    form = ft.Container(
        expand=True,
        padding=40,
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        content=ft.Column(
            [
                ft.Text(
                    "Get Started Now!",
                    size=34,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                ft.Text("Register your account below", color=theme.TEXT_DARK),
                name_field,
                email_field,
                password_field,
                terms_checkbox,
                ft.ElevatedButton(
                    "CREATE AN ACCOUNT",
                    bgcolor=theme.PRIMARY_GREEN,
                    color="white",
                    height=48,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                    ),
                    on_click=do_register,
                ),
                error_text,
                ft.Row(
                    [
                        ft.Text("Already have an account?"),
                        ft.TextButton("Login", on_click=lambda _: page.go("/")),
                    ]
                ),
            ],
            spacing=18,
        ),
    )

    body = ft.ResponsiveRow(
        [
            ft.Container(content=form, col={"sm": 12, "md": 6}),
            ft.Container(
                content=_auth_hero(
                    "Plan today,\nTrack wisely,\nThrive tomorrow.",
                    "Grow your money with clear guidance every day.",
                ),
                col={"sm": 12, "md": 6},
                height=520,
            ),
        ],
        spacing=20,
        run_spacing=20,
    )

    return ft.View(
        route="/register",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, content=body)],
    )
