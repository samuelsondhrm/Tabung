from __future__ import annotations

import flet as ft
from views import theme
from views.main_layout import build_main_layout


def build_support_view(page: ft.Page, user_id: str | None) -> ft.View:
    # Header Section
    header = ft.Column(
        [
            ft.Text(
                "Support",
                size=32,
                weight=ft.FontWeight.BOLD,
                color=theme.MAROON,
            ),
            ft.Text(
                "Find quick answers about Tabung.",
                color=theme.TEXT_DARK,
            ),
        ],
        spacing=2,
    )

    def go_terms(_):
        # Set fallback route agar ketika Terms ditutup, kembali ke Support
        page.session.set("terms_back_route", "/support")
        page.go("/terms")

    # Quick Actions (Hanya Terms, Forgot Password dihilangkan)
    quick_actions = ft.Container(
        content=ft.OutlinedButton(
            "Read Terms & Privacy",
            icon=ft.icons.DESCRIPTION_OUTLINED,
            on_click=go_terms,
            style=ft.ButtonStyle(
                color=theme.TEXT_DARK,
                side=ft.BorderSide(1, theme.TEXT_DARK),
                padding=ft.padding.symmetric(horizontal=20, vertical=18),
            ),
        ),
        alignment=ft.alignment.center_left,
    )

    # Helper untuk item FAQ
    def faq_entry(question: str, answer: str):
        return ft.ExpansionTile(
            title=ft.Text(
                question, weight=ft.FontWeight.W_600, size=14, color=theme.TEXT_DARK
            ),
            controls=[
                ft.Container(
                    padding=ft.padding.only(left=16, right=16, bottom=16),
                    content=ft.Text(
                        answer, size=13, color=theme.TEXT_DARK, opacity=0.8
                    ),
                )
            ],
            icon_color=theme.TEXT_DARK,
            collapsed_text_color=theme.TEXT_DARK,
            text_color=theme.TEXT_DARK,
            initially_expanded=False,
        )

    # FAQ Section
    faq_section = ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=25,
        content=ft.Column(
            [
                ft.Text(
                    "Help & FAQ",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                ),
                ft.Text(
                    "A few quick answers to common questions.", size=12, color="grey"
                ),
                ft.Divider(height=15, color="transparent"),
                ft.Column(
                    [
                        faq_entry(
                            "I can't log in to my account",
                            "Ensure your email and password are correct. If you forgot your password, please go to the login page (logout first) and click 'Forgot Password'.",
                        ),
                        faq_entry(
                            "Why do I need to verify my email?",
                            "Email verification helps us secure your account and ensures you can recover it if you lose access.",
                        ),
                        faq_entry(
                            "Why does my balance look different?",
                            "Tabung tracks manual inputs. Ensure you have recorded all your recent income and expenses accurately.",
                        ),
                        faq_entry(
                            "What are budget alerts?",
                            "Alerts notify you when your spending in a category exceeds the limit you set in the Budget settings.",
                        ),
                        faq_entry(
                            "Is my data safe?",
                            "Yes. Tabung stores your data locally on your device. We do not upload your financial records to any cloud server.",
                        ),
                    ],
                    spacing=0,
                ),
                ft.Divider(),
                ft.Row(
                    [
                        ft.Text(
                            "Want to know more about how we handle your data?",
                            size=12,
                            color=theme.TEXT_DARK,
                        ),
                        ft.TextButton("Read full Terms & Privacy", on_click=go_terms),
                    ],
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=5,
        ),
    )

    # Body Layout
    body = ft.Column(
        [
            header,
            quick_actions,
            faq_section,
        ],
        spacing=theme.GAP,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # Wrap dengan Main Layout (Sidebar + Content)
    return build_main_layout(page, user_id, "/support", body=body)
