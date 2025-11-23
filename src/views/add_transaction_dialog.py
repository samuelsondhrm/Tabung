from __future__ import annotations

import re
from datetime import datetime

import flet as ft

from controllers.transaction_controller import TransactionController
from models.transaction_model import TransactionCategory
from models.goal_budget_model import GoalBudgetModel
from views import theme


def _format_amount(value: str) -> str:
    raw = re.sub(r"[^0-9]", "", value or "")
    if not raw:
        return ""
    number = int(raw)
    return f"{number:,}".replace(",", ".")


def open_add_transaction_dialog(
    page: ft.Page,
    user_id: str,
    on_success_reload,
):
    ctrl = TransactionController()
    accounts_data = ctrl.get_user_accounts(user_id)
    goals_data = GoalBudgetModel.get_goals(user_id)
    has_goals = len(goals_data) > 0

    tx_type_radio = ft.RadioGroup(
        value="Expense",
        content=ft.Row(
            [
                ft.Radio(value="Expense", label="Expense"),
                ft.Radio(value="Income", label="Income"),
            ],
            spacing=30,
        ),
    )

    amount_error = ft.Text("", color=theme.EXPENSE_COLOR, size=12)

    def _on_amount_change(e: ft.ControlEvent):
        amount_field.value = _format_amount(e.control.value)
        page.update()

    amount_field = ft.TextField(
        label="Amount",
        hint_text="0",
        prefix_text="Rp ",
        border_radius=theme.RADIUS,
        bgcolor="white",
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=_on_amount_change,
    )

    def _build_static_category_options() -> list[ft.dropdown.Option]:
        return [
            ft.dropdown.Option(key=cat, text=cat) for cat in TransactionCategory.list()
        ]

    def _build_account_options(source: list[dict]) -> list[ft.dropdown.Option]:
        if not source:
            return [ft.dropdown.Option(key="", text="-- Tambahkan akun dulu --")]
        return [
            ft.dropdown.Option(
                key=item["account_id"],
                text=f"{item['name']} ({item['type']})",
            )
            for item in source
        ]

    goal_options = [ft.dropdown.Option(key=g.goal_id, text=g.name) for g in goals_data]

    goal_dropdown = ft.Dropdown(
        label="Select Saving Goal",
        options=goal_options,
        bgcolor="white",
        visible=False,
        border_radius=theme.RADIUS,
    )

    no_goal_warning = ft.Container(
        content=ft.Text(
            "âš ï¸  Anda belum memiliki Saving Goal. Silakan buat di menu Reports terlebih dahulu.",
            color="red",
            size=12,
        ),
        visible=False,
        padding=10,
        bgcolor="#FFE5E5",
        border_radius=theme.RADIUS,
    )

    # Tombol submit didefinisikan dulu agar bisa diakses di on_category_change
    submit_btn = ft.ElevatedButton(
        "Submit",
        bgcolor=theme.PRIMARY_GREEN,
        color="white",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)),
    )

    def on_category_change(e):
        selected_cat = e.control.value
        if selected_cat == TransactionCategory.SAVINGS:
            if has_goals:
                goal_dropdown.visible = True
                no_goal_warning.visible = False
                submit_btn.disabled = False
            else:
                goal_dropdown.visible = False
                no_goal_warning.visible = True
                submit_btn.disabled = True
        else:
            goal_dropdown.visible = False
            no_goal_warning.visible = False
            submit_btn.disabled = False

        page.update()  # Fix: Gunakan page.update()

    category_dropdown = ft.Dropdown(
        label="Category",
        options=_build_static_category_options(),
        border_radius=theme.RADIUS,
        bgcolor="white",
        value=TransactionCategory.FOOD,
        on_change=on_category_change,
    )

    account_dropdown = ft.Dropdown(
        label="Financial Account",
        options=_build_account_options(accounts_data),
        border_radius=theme.RADIUS,
        bgcolor="white",
        disabled=not accounts_data,
        value=accounts_data[0]["account_id"] if accounts_data else "",
    )

    date_field = ft.TextField(
        label="Date",
        hint_text="YYYY-MM-DD",
        border_radius=theme.RADIUS,
        bgcolor="white",
        value=datetime.now().strftime("%Y-%m-%d"),
        dense=True,
    )

    time_field = ft.TextField(
        label="Time",
        hint_text="HH:MM",
        border_radius=theme.RADIUS,
        bgcolor="white",
        value=datetime.now().strftime("%H:%M"),
        dense=True,
    )

    note_field = ft.TextField(
        label="Description",
        hint_text="Insert description here",
        multiline=True,
        min_lines=2,
        max_lines=3,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )

    error_text = ft.Text("", color=theme.EXPENSE_COLOR)
    dialog: ft.AlertDialog | None = None

    def validate_amount() -> bool:
        if not amount_field.value:
            amount_error.value = "Nominal wajib diisi."
            return False
        amount_error.value = ""
        return True

    def submit_clicked(_):
        if not validate_amount():
            page.update()
            return

        amount_value = (amount_field.value or "").replace(".", "")
        selected_goal_id = None
        if category_dropdown.value == TransactionCategory.SAVINGS:
            selected_goal_id = goal_dropdown.value
            if not selected_goal_id:
                error_text.value = "Harap pilih tujuan tabungan (Saving Goal)."
                page.update()
                return

        result = ctrl.add_transaction(
            user_id=user_id,
            tx_type=tx_type_radio.value or "Expense",
            amount_str=amount_value,
            category=category_dropdown.value or TransactionCategory.OTHER,
            account_id=account_dropdown.value or "",
            date_str=date_field.value or "",
            time_str=time_field.value or "",
            note=note_field.value or "",
            goal_id=selected_goal_id,
        )

        if not result["success"]:
            error_text.value = result["message"]
            page.update()
            return

        if dialog:
            dialog.open = False
        if on_success_reload:
            on_success_reload()

        alert_data = result.get("alert")
        if alert_data and alert_data.get("alert_triggered"):
            page.snack_bar = ft.SnackBar(
                content=ft.Column(
                    [
                        ft.Text("Transaksi tersimpan.", color="white"),
                        ft.Text(
                            alert_data["message"],
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        ),
                    ],
                    spacing=2,
                    tight=True,
                ),
                bgcolor=theme.EXPENSE_COLOR,
                show_close_icon=True,
                duration=5000,
            )
        else:
            page.snack_bar = ft.SnackBar(
                ft.Text("Transaction added."),
                bgcolor=theme.PRIMARY_GREEN,
            )

        page.snack_bar.open = True
        page.update()

    def cancel_clicked(_):
        if dialog:
            dialog.open = False
        page.update()

    date_time_row = ft.Row(
        [
            ft.Container(expand=2, content=date_field),
            ft.Container(expand=1, content=time_field),
        ],
        spacing=12,
    )

    submit_btn.on_click = submit_clicked

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=theme.CREAM,
        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
        content=ft.Container(
            width=420,
            padding=20,
            content=ft.Column(
                [
                    ft.Text(
                        "Add Transaction",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Divider(),
                    ft.Text("Type", weight=ft.FontWeight.BOLD),
                    tx_type_radio,
                    amount_field,
                    amount_error,
                    date_time_row,
                    category_dropdown,
                    goal_dropdown,
                    no_goal_warning,
                    account_dropdown,
                    note_field,
                    error_text,
                ],
                tight=True,
                spacing=12,
            ),
        ),
        actions=[
            ft.TextButton("Cancel", on_click=cancel_clicked),
            submit_btn,
        ],
        actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    page.dialog = dialog
    dialog.open = True
    page.update()
