from __future__ import annotations
import flet as ft

from views import theme
from views.dashboard_view import build_dashboard_view
from views.login_view import build_login_view
from views.otp_verification_view import build_otp_view
from views.profile_view import build_profile_view
from views.registration_view import build_registration_view
from views.reports_view import build_reports_view
from views.transactions_view import build_transactions_view
from views.terms_privacy_view import build_terms_privacy_view
from views.forgot_password_view import build_forgot_password_view
from views.reset_password_view import build_reset_password_view
from views.support_view import build_support_view


def run_app(page: ft.Page):
    # --- SETUP WINDOW & THEME ---
    page.title = "Tabung: Tracker Budget & Keuangan"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.CREAM
    page.scroll = ft.ScrollMode.AUTO

    # --- LOGO SETUP ---
    # Ganti "img/logo-brown.png" dengan path file icon .png/.ico Anda
    page.window.icon = "img/logo.png"

    page.update()

    def check_auto_login():
        if page.client_storage.contains_key("remember_me"):
            remember_me = page.client_storage.get("remember_me")
            if remember_me:
                user_id = page.client_storage.get("user_id")
                user_email = page.client_storage.get("user_email")
                session_id = page.client_storage.get("session_id")

                if user_id and user_email and session_id:
                    # Restore session
                    page.session.set("user_id", user_id)
                    page.session.set("user_email", user_email)
                    page.session.set("session_id", session_id)
                    return True
        return False

    def _build_view_for(route: str) -> ft.View:
        user_id = page.session.get("user_id")

        # Public Routes
        if route in ("/", "/login"):
            return build_login_view(page)
        if route == "/register":
            return build_registration_view(page)
        if route == "/otp":
            return build_otp_view(page, page.session.get("pending_email"))
        if route == "/terms":
            return build_terms_privacy_view(page)
        if route == "/forgot":
            return build_forgot_password_view(page)
        if route == "/reset":
            return build_reset_password_view(page)

        # Protected Routes
        if not user_id:
            page.go("/")
            return build_login_view(page)

        if route == "/dashboard":
            return build_dashboard_view(page, user_id)
        if route == "/transactions":
            return build_transactions_view(page, user_id)
        if route == "/reports":
            return build_reports_view(page, user_id)
        if route == "/profile":
            return build_profile_view(page, user_id)
        if route == "/support":
            return build_support_view(page, user_id)

        # Default fallback
        page.go("/")
        return build_login_view(page)

    def route_change(e: ft.RouteChangeEvent):
        page.views.clear()
        page.views.append(_build_view_for(e.route))
        page.update()

    page.on_route_change = route_change

    # Check for auto-login and redirect to dashboard if logged in
    if check_auto_login():
        page.go("/dashboard")
    else:
        page.go("/")


if __name__ == "__main__":
    ft.app(target=run_app, assets_dir="..")
