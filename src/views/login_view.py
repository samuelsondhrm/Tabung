from __future__ import annotations

import flet as ft

from views import theme
from views.auth_utils import auth_service


def _auth_hero(
    title: str,
    subtitle: str,
    logo_src: str | None = None,
    hero_bg_src: str | None = None,
) -> ft.Container:
    if hero_bg_src:
        bg_layer = ft.Container(
            expand=True,
            alignment=ft.alignment.center,
            content=ft.Image(
                src=hero_bg_src,
                fit=ft.ImageFit.COVER,
                expand=True,
                width=float("inf"),
                height=float("inf"),
            ),
        )
    else:
        bg_layer = ft.Container(
            expand=True,
            gradient=ft.LinearGradient(
                colors=["#12372A", "#560319", "#0B3B2F"],
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
            ),
        )

    if logo_src:
        logo_layer = ft.Image(src=logo_src, height=40, fit=ft.ImageFit.CONTAIN)
    else:
        logo_layer = ft.Text(
            "Tabung", size=28, weight=ft.FontWeight.BOLD, color="white"
        )

    return ft.Container(
        expand=True,
        border_radius=theme.RADIUS,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Stack(
            [
                bg_layer,
                ft.Container(
                    padding=30,
                    content=ft.Column(
                        [
                            ft.Column([logo_layer], spacing=4),
                            ft.Column(
                                [
                                    ft.Text(
                                        title,
                                        size=38,
                                        weight=ft.FontWeight.BOLD,
                                        color="white",
                                    ),
                                    ft.Text(subtitle, color="white", size=16),
                                ],
                                spacing=8,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        expand=True,
                    ),
                ),
            ],
            expand=True,
        ),
    )


def build_login_view(page: ft.Page) -> ft.View:
    email_field = ft.TextField(
        label="Email Address",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
        height=56,
    )
    password_field = ft.TextField(
        label="Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        border_radius=theme.RADIUS,
        password=True,
        can_reveal_password=True,
        bgcolor="white",
        height=56,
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

    def on_signup_hover(e: ft.HoverEvent):
        signup_text.style = ft.TextStyle(
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
            weight=ft.FontWeight.BOLD,
            color=theme.PRIMARY_GREEN,
        )
        page.update()

    def on_signup_click(_):
        page.go("/register")

    signup_text = ft.Text(
        "Sign up",
        style=ft.TextStyle(
            weight=ft.FontWeight.BOLD,
            color=theme.PRIMARY_GREEN,
        ),
    )

    signup_link = ft.GestureDetector(
        on_tap=on_signup_click,
        on_hover=on_signup_hover,
        mouse_cursor=ft.MouseCursor.CLICK,
        content=signup_text,
    )

    form = ft.Container(
        expand=True,
        padding=40,
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        alignment=ft.alignment.center,
        content=ft.Column(
            [
                ft.Text(
                    "Welcome Back,",
                    size=42,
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
                        ft.Text("Don't have an account?", color=theme.TEXT_DARK),
                        signup_link,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=6,
                ),
            ],
            spacing=18,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    body = ft.Row(
        [
            ft.Container(content=form, expand=True),
            ft.Container(
                content=_auth_hero(
                    "Plan today,\nTrack wisely,\nThrive tomorrow.",
                    "Your modern way to track, plan, and grow your money — all in one trusted app.",
                    logo_src="img/logo-white.png",  # placeholder logo
                    hero_bg_src="img/login-bg.png",  # placeholder image gradient
                ),
                expand=True,
            ),
        ],
        expand=True,
        spacing=20,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return ft.View(
        route="/",
        bgcolor=theme.CREAM,
        controls=[
            ft.Container(
                padding=40,
                content=body,
                expand=True,
            )
        ],
    )


def _show_placeholder(page: ft.Page, message: str) -> None:
    page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=theme.MAROON)
    page.snack_bar.open = True
    page.update()
