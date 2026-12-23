from __future__ import annotations

import re
import flet as ft

from controllers.profile_controller import ProfileController
from controllers.user_controller import UserController
from models.profile_model import FinancialAccountType
from models.user_model import UserModel
from views import theme
from views.main_layout import build_main_layout, clear_login


def _format_amount(value: str) -> str:
    """Format string input to number with thousands separator (dots)"""
    if not value:
        return ""
    clean_val = re.sub(r"[^0-9]", "", str(value))
    if not clean_val:
        return ""
    return "{:,}".format(int(clean_val)).replace(",", ".")


def _show_snackbar(page: ft.Page, message: str, is_error: bool = False):
    """Show a snackbar notification"""
    page.snack_bar = ft.SnackBar(
        ft.Text(message, color="white"),
        bgcolor=theme.EXPENSE_COLOR if is_error else theme.PRIMARY_GREEN,
    )
    page.snack_bar.open = True
    page.update()


def _profile_header(user: UserModel) -> ft.Container:
    """Profile header with avatar and basic info"""
    initials = "".join([word[0].upper() for word in user.name.split()[:2]])

    avatar = ft.Container(
        width=100,
        height=100,
        border_radius=50,
        bgcolor=theme.MAROON,
        alignment=ft.alignment.center,
        content=ft.Text(
            initials,
            size=36,
            weight=ft.FontWeight.BOLD,
            color="white",
        ),
    )

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=30,
        shadow=theme.SHADOW,
        content=ft.Column(
            [
                avatar,
                ft.Text(
                    user.name,
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    user.email,
                    size=14,
                    color=theme.TEXT_DARK,
                    opacity=0.7,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.icons.VERIFIED, color=theme.PRIMARY_GREEN, size=16
                            ),
                            ft.Text(
                                "Verified Account",
                                size=12,
                                color=theme.PRIMARY_GREEN,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ],
                        spacing=6,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    visible=user.is_verified,
                ),
            ],
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def _personal_info_section(
    page: ft.Page, user: UserModel, user_controller: UserController
) -> ft.Container:
    """Section for editing personal information"""
    name_field = ft.TextField(
        label="Full Name",
        value=user.name,
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.PERSON_OUTLINE,
    )

    email_field = ft.TextField(
        label="Email Address",
        value=user.email,
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.EMAIL_OUTLINED,
        read_only=True,
        disabled=True,
    )

    def save_personal_info(_):
        new_name = (name_field.value or "").strip()
        if not new_name:
            _show_snackbar(page, "Name cannot be empty", is_error=True)
            return

        if new_name == user.name:
            _show_snackbar(page, "No changes detected")
            return

        user.rename(new_name)
        _show_snackbar(page, "Profile updated successfully!")

    save_btn = ft.ElevatedButton(
        "Save Changes",
        bgcolor=theme.PRIMARY_GREEN,
        color="white",
        height=48,
        icon=ft.icons.SAVE_OUTLINED,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)),
        on_click=save_personal_info,
    )

    return theme.card_container(
        ft.Text(
            "Personal Information",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        name_field,
        email_field,
        ft.Text(
            "💡 Email cannot be changed for security reasons",
            size=12,
            color=theme.TEXT_DARK,
            opacity=0.6,
            italic=True,
        ),
        save_btn,
    )


def _password_section(
    page: ft.Page, user: UserModel, user_controller: UserController
) -> ft.Container:
    """Section for changing password"""
    current_password = ft.TextField(
        label="Current Password",
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.LOCK_OUTLINE,
    )

    new_password = ft.TextField(
        label="New Password",
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.LOCK_OUTLINE,
    )

    confirm_password = ft.TextField(
        label="Confirm New Password",
        password=True,
        can_reveal_password=True,
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.LOCK_OUTLINE,
    )

    def change_password(_):
        current = current_password.value or ""
        new = new_password.value or ""
        confirm = confirm_password.value or ""

        if not current or not new or not confirm:
            _show_snackbar(page, "All fields are required", is_error=True)
            return

        if new != confirm:
            _show_snackbar(page, "New passwords don't match", is_error=True)
            return

        if len(new) < 6:
            _show_snackbar(
                page, "Password must be at least 6 characters", is_error=True
            )
            return

        result = user_controller.change_password(user.email, current, new)

        if result["success"]:
            _show_snackbar(page, "Password changed successfully!")
            current_password.value = ""
            new_password.value = ""
            confirm_password.value = ""
            page.update()
        else:
            _show_snackbar(page, result["message"], is_error=True)

    change_password_btn = ft.ElevatedButton(
        "Change Password",
        bgcolor=theme.MAROON,
        color="white",
        height=48,
        icon=ft.icons.SECURITY_OUTLINED,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)),
        on_click=change_password,
    )

    return theme.card_container(
        ft.Text(
            "Security",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        current_password,
        new_password,
        confirm_password,
        change_password_btn,
    )


def _financial_settings_section(
    page: ft.Page, user_id: str, profile_controller: ProfileController
) -> ft.Container:
    """Section for financial targets and settings"""
    profile_result = profile_controller.get_profile_data(user_id)
    profile = profile_result.get("data") if profile_result.get("success") else None

    monthly_budget = profile.monthly_budget if profile else 0.0
    savings_target = profile.target_savings if profile else 0.0

    # Format saat fokus lepas: mengubah nilai di tiap ketikan membuat angka teracak
    def on_budget_blur(e):
        e.control.value = _format_amount(e.control.value)
        e.control.update()

    def on_savings_blur(e):
        e.control.value = _format_amount(e.control.value)
        e.control.update()

    budget_field = ft.TextField(
        label="Monthly Budget",
        value=_format_amount(str(int(monthly_budget))),
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        suffix_text="IDR",
        on_blur=on_budget_blur,
    )

    savings_field = ft.TextField(
        label="Savings Target",
        value=_format_amount(str(int(savings_target))),
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.SAVINGS_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        suffix_text="IDR",
        on_blur=on_savings_blur,
    )

    def save_financial_settings(_):
        try:
            budget_val = (budget_field.value or "0").replace(".", "")
            savings_val = (savings_field.value or "0").replace(".", "")

            budget = float(budget_val)
            savings = float(savings_val)

            if budget < 0 or savings < 0:
                _show_snackbar(page, "Values cannot be negative", is_error=True)
                return

            budget_result = profile_controller.set_monthly_budget(user_id, budget)
            savings_result = profile_controller.set_savings_goal(user_id, savings)

            if budget_result["success"] and savings_result["success"]:
                _show_snackbar(page, "Financial targets updated successfully!")
            else:
                _show_snackbar(page, "Failed to update targets", is_error=True)

        except ValueError:
            _show_snackbar(page, "Please enter valid numbers", is_error=True)

    save_btn = ft.ElevatedButton(
        "Update Targets",
        bgcolor=theme.PRIMARY_GREEN,
        color="white",
        height=48,
        icon=ft.icons.TRENDING_UP,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)),
        on_click=save_financial_settings,
    )

    return theme.card_container(
        ft.Text(
            "Financial Goals",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        budget_field,
        savings_field,
        ft.Text(
            "💡 Set your monthly budget and savings targets to track your progress",
            size=12,
            color=theme.TEXT_DARK,
            opacity=0.6,
            italic=True,
        ),
        save_btn,
    )


def _account_actions_section(page: ft.Page) -> ft.Container:
    """Section for account actions like logout"""

    def logout(_):
        clear_login(page)
        page.go("/login")

    logout_btn = ft.OutlinedButton(
        "Logout",
        icon=ft.icons.LOGOUT,
        height=48,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
            side=ft.BorderSide(color=theme.EXPENSE_COLOR, width=2),
            color=theme.EXPENSE_COLOR,
        ),
        on_click=logout,
    )

    return theme.card_container(
        ft.Text(
            "Account Actions",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        logout_btn,
    )


def _financial_accounts_section(
    page: ft.Page, user_id: str, profile_controller: ProfileController
) -> ft.Container:
    """Section for managing financial accounts"""

    accounts_column = ft.Column(spacing=8)

    def load_accounts():
        """Load and display all financial accounts"""
        accounts_column.controls.clear()

        profile_result = profile_controller.get_profile_data(user_id)
        if not profile_result.get("success"):
            accounts_column.controls.append(
                ft.Text(
                    "No accounts found", color=theme.TEXT_DARK, opacity=0.5, italic=True
                )
            )
            page.update()
            return

        profile = profile_result.get("data")
        accounts = profile.accounts if profile else []

        if not accounts:
            accounts_column.controls.append(
                ft.Text(
                    "No accounts yet. Add your first account below.",
                    color=theme.TEXT_DARK,
                    opacity=0.5,
                    italic=True,
                )
            )
        else:
            for account in accounts:
                account_card = ft.Container(
                    bgcolor="white",
                    border_radius=theme.RADIUS,
                    padding=15,
                    content=ft.Row(
                        [
                            ft.Container(
                                width=48,
                                height=48,
                                border_radius=24,
                                bgcolor=theme.PRIMARY_GREEN
                                if account.is_default
                                else theme.LIGHT_CREAM,
                                alignment=ft.alignment.center,
                                content=ft.Icon(
                                    ft.icons.ACCOUNT_BALANCE_WALLET,
                                    color="white"
                                    if account.is_default
                                    else theme.TEXT_DARK,
                                    size=24,
                                ),
                            ),
                            ft.Column(
                                [
                                    ft.Row(
                                        [
                                            ft.Text(
                                                account.name,
                                                size=15,
                                                weight=ft.FontWeight.BOLD,
                                                color=theme.TEXT_DARK,
                                            ),
                                            ft.Container(
                                                content=ft.Text(
                                                    "DEFAULT",
                                                    size=10,
                                                    color="white",
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                bgcolor=theme.PRIMARY_GREEN,
                                                padding=ft.padding.symmetric(
                                                    horizontal=6, vertical=2
                                                ),
                                                border_radius=4,
                                                visible=account.is_default,
                                            ),
                                        ],
                                        spacing=8,
                                    ),
                                    ft.Text(
                                        f"{account.type} • {theme.format_currency(account.balance)}",
                                        size=12,
                                        color=theme.TEXT_DARK,
                                        opacity=0.7,
                                    ),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )
                accounts_column.controls.append(account_card)

        page.update()

    load_accounts()

    account_name_field = ft.TextField(
        label="Account Name",
        hint_text="e.g., Main Wallet, BCA Savings",
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.LABEL_OUTLINE,
    )

    account_type_dropdown = ft.Dropdown(
        label="Account Type",
        border_radius=theme.RADIUS,
        bgcolor="white",
        options=[
            ft.dropdown.Option(acc_type) for acc_type in FinancialAccountType.list()
        ],
        value=FinancialAccountType.CASH,
    )

    initial_balance_field = ft.TextField(
        label="Initial Balance",
        hint_text="0",
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.PAYMENTS_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        suffix_text="IDR",
        value="",
    )

    # Add on_blur handler for auto-formatting
    initial_balance_field.on_blur = (
        lambda e: setattr(
            initial_balance_field, "value", _format_amount(e.control.value)
        )
        or page.update()
    )

    account_number_field = ft.TextField(
        label="Account Number (Optional)",
        hint_text="For bank accounts",
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.NUMBERS,
    )

    def add_account(_):
        name = (account_name_field.value or "").strip()
        acc_type = account_type_dropdown.value
        acc_number = (account_number_field.value or "").strip() or None

        try:
            # Remove dots before parsing
            raw_balance = (initial_balance_field.value or "0").replace(".", "")
            balance = float(raw_balance)
        except ValueError:
            _show_snackbar(page, "Please enter a valid balance", is_error=True)
            return

        if not name:
            _show_snackbar(page, "Please enter an account name", is_error=True)
            return

        if balance < 0:
            _show_snackbar(page, "Balance cannot be negative", is_error=True)
            return

        account_data = {
            "name": name,
            "type": acc_type,
            "balance": balance,
            "account_number": acc_number,
        }

        result = profile_controller.add_financial_account(user_id, account_data)

        if result["success"]:
            _show_snackbar(page, "Financial account added successfully!")
            account_name_field.value = ""
            account_number_field.value = ""
            initial_balance_field.value = ""
            account_type_dropdown.value = FinancialAccountType.CASH
            load_accounts()
        else:
            _show_snackbar(page, result["message"], is_error=True)

    add_account_btn = ft.ElevatedButton(
        "Add Account",
        bgcolor=theme.PRIMARY_GREEN,
        color="white",
        height=48,
        icon=ft.icons.ADD_CARD,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)),
        on_click=add_account,
    )

    return theme.card_container(
        ft.Text(
            "Financial Accounts",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        ft.Text(
            "Manage your financial accounts",
            size=12,
            color=theme.TEXT_DARK,
            opacity=0.6,
        ),
        accounts_column,
        ft.Divider(height=1, color="#D9D2C3"),
        ft.Text(
            "Add New Account",
            size=14,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        account_name_field,
        account_type_dropdown,
        initial_balance_field,
        account_number_field,
        ft.Text(
            "💡 These accounts will be available when adding transactions",
            size=12,
            color=theme.TEXT_DARK,
            opacity=0.6,
            italic=True,
        ),
        add_account_btn,
    )


def build_profile_view(page: ft.Page, user_id: str) -> ft.View:
    """Build the profile view"""
    user_controller = UserController()
    profile_controller = ProfileController()

    user = UserModel.find_by_email(str(page.session.get("user_email")))
    if not user:
        page.go("/login")
        return ft.View(route="/profile", controls=[])

    header = _profile_header(user)
    personal_info = _personal_info_section(page, user, user_controller)
    password_section = _password_section(page, user, user_controller)
    financial_settings = _financial_settings_section(page, user_id, profile_controller)
    financial_accounts = _financial_accounts_section(page, user_id, profile_controller)
    account_actions = _account_actions_section(page)

    left_column = ft.Column(
        [
            header,
            personal_info,
            password_section,
        ],
        spacing=theme.GAP,
        expand=True,
    )

    right_column = ft.Column(
        [
            financial_settings,
            financial_accounts,
            account_actions,
        ],
        spacing=theme.GAP,
        expand=True,
    )

    content = ft.Row(
        [
            ft.Container(content=left_column, expand=True),
            ft.Container(content=right_column, expand=True),
        ],
        spacing=theme.GAP,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    main_content = ft.Column(
        [
            ft.Row(
                [
                    ft.Text(
                        "Profile Settings",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            content,
        ],
        spacing=theme.GAP,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    return build_main_layout(page, user_id, "/profile", body=main_content)
