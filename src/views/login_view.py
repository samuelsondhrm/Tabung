from __future__ import annotations

import flet as ft

from views import theme
from utils.auth_utils import auth_service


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
    identifier_field = ft.TextField(
        label="Email or Username",
        prefix_icon=ft.icons.PERSON_OUTLINED,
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
        identifier = (identifier_field.value or "").strip()
        password = password_field.value or ""
        if not identifier or not password:
            error_text.value = "Please fill in your email/username and password."
            page.update()
            return

        result = auth_service.login(identifier, password)
        if not result.get("success"):
            error_text.value = result.get("message", "Login failed.")
            page.update()
            return

        user = result["user"]
        session_id = result.get("session_id")

        page.session.set("user_id", user.user_id)
        page.session.set("user_email", user.email)
        page.session.set("session_id", session_id)

        if remember_me.value:
            page.client_storage.set("remember_me", True)
            page.client_storage.set("user_id", user.user_id)
            page.client_storage.set("user_email", user.email)
            page.client_storage.set("session_id", session_id)
        else:
            page.client_storage.remove("remember_me")
            page.client_storage.remove("user_id")
            page.client_storage.remove("user_email")
            page.client_storage.remove("session_id")

        error_text.value = ""
        page.go("/dashboard")

    signup_text = ft.Text(
        "Sign up", weight=ft.FontWeight.BOLD, color=theme.PRIMARY_GREEN
    )
    signup_btn = ft.TextButton(
        content=signup_text,
        on_click=lambda _: page.go("/register"),
        style=ft.ButtonStyle(padding=0, overlay_color="transparent"),
    )

    def on_signup_hover(e: ft.HoverEvent):
        signup_text.style = ft.TextStyle(
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
            weight=ft.FontWeight.BOLD,
            color=theme.PRIMARY_GREEN,
        )
        page.update()

    signup_btn.on_hover = on_signup_hover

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
                identifier_field,
                password_field,
                ft.Row(
                    [
                        remember_me,
                        ft.TextButton(
                            "Forgot password?",
                            on_click=lambda _: page.go("/forgot"),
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
                        signup_btn,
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
                    logo_src="img/logo-white.png",
                    hero_bg_src="img/login-bg.png",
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
        controls=[ft.Container(padding=40, content=body, expand=True)],
    )
