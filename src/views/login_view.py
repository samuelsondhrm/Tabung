from __future__ import annotations

import flet as ft

from views import theme
from views.auth_utils import auth_service


def _auth_hero(title: str, subtitle: str) -> ft.Container:
    return ft.Container(
        expand=True,
        border_radius=theme.RADIUS,
        gradient=ft.LinearGradient(
            colors=["#12372A", "#560319", "#0B3B2F"],
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
        ),
        padding=30,
        content=ft.Column(
            [
                ft.Text("Tabung", size=28, weight=ft.FontWeight.BOLD, color="white"),
                ft.Text("Tracker Budget dan Keuangan", color="white70"),
                ft.Container(height=20),
                ft.Text(title, size=38, weight=ft.FontWeight.BOLD, color="white"),
                ft.Text(subtitle, color="white", size=16),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            expand=True,
        ),
    )


def build_login_view(page: ft.Page) -> ft.View:
    email_field = ft.TextField(
        label="Email Address",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )
    password_field = ft.TextField(
        label="Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        border_radius=theme.RADIUS,
        password=True,
        can_reveal_password=True,
        bgcolor="white",
    )
    remember_me = ft.Checkbox(label="Remember me")
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def do_login(_):
        email = (email_field.value or "").strip()
        password = password_field.value or ""
        if not email or not password:
            error_text.value = "Mohon isi email dan password."
            page.update()
            return
        result = auth_service.login(email, password)
        if not result.get("success"):
            error_text.value = result.get("message", "Login gagal.")
            page.update()
            return
        user = result["user"]
        page.session.set("user_id", user.user_id)
        page.session.set("user_email", user.email)
        error_text.value = ""
        page.go("/dashboard")

    form = ft.Container(
        expand=True,
        padding=40,
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        content=ft.Column(
            [
                ft.Text(
                    "Welcome Back,",
                    size=34,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                ft.Text("Please login to your account", color=theme.TEXT_DARK),
                email_field,
                password_field,
                ft.Row(
                    [
                        remember_me,
                        ft.TextButton(
                            "Forgot password?",
                            on_click=lambda _: _show_placeholder(
                                page, "Recovery link akan tersedia nanti."
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.ElevatedButton(
                    "LOGIN",
                    bgcolor=theme.PRIMARY_GREEN,
                    color="white",
                    height=48,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                    ),
                    on_click=do_login,
                ),
                error_text,
                ft.Row(
                    [
                        ft.Text("Don't have an account?"),
                        ft.TextButton(
                            "Sign up", on_click=lambda _: page.go("/register")
                        ),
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
                    "Your modern way to monitor and grow your money.",
                ),
                col={"sm": 12, "md": 6},
                height=500,
            ),
        ],
        spacing=20,
        run_spacing=20,
    )

    return ft.View(
        route="/",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, content=body)],
    )


def _show_placeholder(page: ft.Page, message: str) -> None:
    page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=theme.MAROON)
    page.snack_bar.open = True
    page.update()
