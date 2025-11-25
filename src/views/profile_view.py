from __future__ import annotations


import flet as ft

from controllers.profile_controller import ProfileController
from controllers.user_controller import UserController
from models.user_model import UserModel
from views import theme
from views.main_layout import build_main_layout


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
    # Get initials from name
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

        # Update the user name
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

    budget_field = ft.TextField(
        label="Monthly Budget",
        value=str(monthly_budget),
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        suffix_text="IDR",
    )

    savings_field = ft.TextField(
        label="Savings Target",
        value=str(savings_target),
        border_radius=theme.RADIUS,
        bgcolor="white",
        prefix_icon=ft.icons.SAVINGS_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        suffix_text="IDR",
    )

    def save_financial_settings(_):
        try:
            budget = float(budget_field.value or 0)
            savings = float(savings_field.value or 0)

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
        page.session.clear()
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


def build_profile_view(page: ft.Page, user_id: str) -> ft.View:
    """Build the profile view"""
    user_controller = UserController()
    profile_controller = ProfileController()

    # Get user data
    user = UserModel.find_by_email(str(page.session.get("user_email")))
    if not user:
        page.go("/login")
        return ft.View(route="/profile", controls=[])

    # Build sections
    header = _profile_header(user)
    personal_info = _personal_info_section(page, user, user_controller)
    password_section = _password_section(page, user, user_controller)
    financial_settings = _financial_settings_section(page, user_id, profile_controller)
    account_actions = _account_actions_section(page)

    # Layout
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
