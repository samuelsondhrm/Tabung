from __future__ import annotations

import flet as ft
from views import theme


_TERMS_TEXT = """
TABUNG — TERMS & PRIVACY POLICY

Last updated: 2025-11-24

1. Overview
Tabung is a personal finance tracker that helps you record income and expenses, set saving targets, and view spending reports. Tabung is designed for individual use and stores your data locally on your device.

2. Eligibility
You must be at least 13 years old to use Tabung. By creating an account, you confirm that you meet this requirement.

3. Account Registration and Security
- You must provide a unique username, a valid email address, and a password.
- You are responsible for maintaining the confidentiality of your password and OTP codes.
- You agree not to share your account with others or impersonate other users.

4. Email Verification and OTP
- We send OTP codes to your email to verify ownership and to reset passwords.
- OTP codes expire after a short time and can only be used once.
- If you repeatedly enter incorrect OTP codes, verification may be temporarily blocked.

5. Data We Collect
Tabung only collects data you explicitly enter, including:
- Transaction data: date, time, category, note, method, type (income/expense), and amount.
- Saving targets and budget settings.
- Basic account data: username, email, password hash, verification status.
Tabung does not collect biometric data, location data, contacts, or device identifiers.

6. Where Your Data Is Stored
- All finance and account data are stored locally in a SQLite database on your device.
- Tabung does not upload your transaction history to a cloud server.

7. How Your Data Is Used
Your data is used to:
- Display your transaction history and reports.
- Calculate monthly statistics, charts, and budget progress.
- Trigger in-app alerts when budgets are exceeded.
- Support login, verification, and password reset.
Tabung does not sell or share your personal data with third parties.

8. Notifications and Reminders
Tabung may schedule reminders or alerts within the app (e.g., daily input reminders or budget warnings). These are generated from your own data.

9. Data Retention
- Your data remains on your device until you delete it or uninstall the app.
- Uninstalling Tabung removes the local database unless you have manually backed it up.

10. User Responsibilities
You agree to:
- Enter accurate information.
- Use Tabung for lawful personal finance purposes.
- Not attempt to reverse engineer or disrupt the app's operation.

11. Intellectual Property
Tabung, its UI, logos, and source code are protected by the project's license and applicable law. You may not copy, resell, or redistribute the app without permission.

12. Disclaimer
Tabung provides tracking and analysis tools. It is not a certified financial advisory service. Decisions you make based on Tabung are your responsibility.

13. Changes to This Policy
We may update these Terms & Privacy Policy to improve clarity or features. Your continued use of Tabung means you accept the updated policy.

14. Contact
For questions, please contact the Tabung development team through the Support page.

By using Tabung, you acknowledge that you have read and agreed to these Terms & Privacy Policy.
""".strip()


def build_terms_privacy_view(page: ft.Page) -> ft.View:
    def close(_):
        # Cek apakah ada rute fallback khusus di session (misal dari /support)
        fallback_route = page.session.get("terms_back_route")

        if fallback_route:
            # Hapus dari session agar tidak persisten
            page.session.remove("terms_back_route")
            page.go(fallback_route)
        else:
            # Default behavior (untuk akses dari halaman Register)
            page.go("/register")

    close_btn = ft.IconButton(
        icon=ft.icons.CLOSE_ROUNDED,
        on_click=close,
        icon_color=theme.TEXT_DARK,
        tooltip="Close",
    )

    header = ft.Row(
        [
            ft.Text(
                "Terms & Privacy",
                size=26,
                weight=ft.FontWeight.BOLD,
                color=theme.MAROON,
                expand=True,
            ),
            close_btn,
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    content = ft.Column(
        [
            ft.Text(
                _TERMS_TEXT,
                color=theme.TEXT_DARK,
                selectable=True,
            )
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    card = ft.Container(
        bgcolor=theme.CREAM,
        border_radius=theme.RADIUS,
        padding=30,
        expand=True,
        content=ft.Column(
            [header, ft.Divider(), content],
            spacing=12,
            expand=True,
        ),
    )

    return ft.View(
        route="/terms",
        bgcolor=theme.CREAM,
        controls=[ft.Container(padding=40, expand=True, content=card)],
    )
