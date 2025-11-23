from __future__ import annotations

import re
import flet as ft

from views import theme
from utils.auth_utils import auth_service
from views.login_view import _auth_hero


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def build_registration_view(page: ft.Page) -> ft.View:
    draft = page.session.get("reg_draft") or {}

    name_field = ft.TextField(
        label="Username",
        prefix_icon=ft.icons.PERSON_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
        height=56,
        value=draft.get("name", ""),
    )
    email_field = ft.TextField(
        label="Email Address",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        border_radius=theme.RADIUS,
        bgcolor="white",
        height=56,
        value=draft.get("email", ""),
    )
    password_field = ft.TextField(
        label="Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
        height=56,
        value=draft.get("password", ""),
    )
    confirm_password_field = ft.TextField(
        label="Confirm Password",
        prefix_icon=ft.icons.LOCK_OUTLINED,
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
        height=56,
        value=draft.get("confirm_password", ""),
    )

    terms_checkbox = ft.Checkbox(
        label="By signing up, I agree to the Terms & Privacy.",
        value=bool(draft.get("terms_checked", False)),
    )
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    def _save_draft():
        page.session.set(
            "reg_draft",
            {
                "name": name_field.value or "",
                "email": email_field.value or "",
                "password": password_field.value or "",
                "confirm_password": confirm_password_field.value or "",
                "terms_checked": bool(terms_checkbox.value),
            },
        )

    def _on_any_change(_=None):
        _save_draft()

    name_field.on_change = _on_any_change
    email_field.on_change = _on_any_change
    password_field.on_change = _on_any_change
    confirm_password_field.on_change = _on_any_change
    terms_checkbox.on_change = _on_any_change

    def do_register(_):
        name = (name_field.value or "").strip()
        email = (email_field.value or "").strip()
        password = password_field.value or ""
        confirm_password = confirm_password_field.value or ""

        if not name or not email or not password or not confirm_password:
            error_text.value = "Please complete all fields."
            page.update()
            return

        if not _EMAIL_RE.match(email):
            error_text.value = "Please enter a valid email address."
            page.update()
            return

        if password != confirm_password:
            error_text.value = "Confirm password does not match."
            page.update()
            return

        if not terms_checkbox.value:
            error_text.value = "You must agree to the Terms & Privacy."
            page.update()
            return

        result = auth_service.register(name=name, email=email, password=password)
        if not result.get("success"):
            error_text.value = result.get("message", "Registration failed.")
            page.update()
            return

        error_text.value = ""
        page.session.remove("reg_draft")
        page.session.set("pending_email", email)
        page.go("/otp")

    login_text = ft.Text(
        "Login",
        weight=ft.FontWeight.BOLD,
        color=theme.PRIMARY_GREEN,
    )

    login_btn = ft.TextButton(
        content=login_text,
        on_click=lambda _: page.go("/"),
        style=ft.ButtonStyle(padding=0, overlay_color="transparent"),
    )

    def on_login_hover(e: ft.HoverEvent):
        login_text.style = ft.TextStyle(
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
            weight=ft.FontWeight.BOLD,
            color=theme.PRIMARY_GREEN,
        )
        page.update()

    login_btn.on_hover = on_login_hover

    def open_terms(_):
        _save_draft()
        page.go("/terms")

    terms_btn_text = ft.Text(
        "Terms & Privacy",
        weight=ft.FontWeight.BOLD,
        color=theme.TEXT_DARK,
    )
    terms_btn = ft.TextButton(
        content=terms_btn_text,
        on_click=open_terms,
        style=ft.ButtonStyle(padding=0, overlay_color="transparent"),
    )

    def on_terms_hover(e: ft.HoverEvent):
        terms_btn_text.style = ft.TextStyle(
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        )
        page.update()

    terms_btn.on_hover = on_terms_hover

    terms_row = ft.Row(
        [
            ft.Checkbox(
                value=terms_checkbox.value,
                on_change=lambda e: setattr(terms_checkbox, "value", e.control.value),
            ),
            ft.Text("By signing up, I agree to the "),
            terms_btn,
            ft.Text("."),
        ],
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        wrap=True,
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
                    "Get Started Now!",
                    size=42,
                    weight=ft.FontWeight.BOLD,
                    color=theme.MAROON,
                ),
                ft.Text("Register your account below", color=theme.TEXT_DARK),
                name_field,
                email_field,
                password_field,
                confirm_password_field,
                terms_row,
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
                        ft.Text("Already have an account?", color=theme.TEXT_DARK),
                        login_btn,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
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
        route="/register",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, content=body, expand=True)],
    )
