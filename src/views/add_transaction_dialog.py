from __future__ import annotations

import re
from datetime import datetime

import flet as ft

from controllers.transaction_controller import TransactionController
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
    categories_data = ctrl.get_user_categories(user_id, "Expense")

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

    def _build_category_options(source: list[dict]) -> list[ft.dropdown.Option]:
        if not source:
            return [ft.dropdown.Option(key="", text="-- Tambahkan kategori dulu --")]
        return [
            ft.dropdown.Option(key=item["category_id"], text=item["name"])
            for item in source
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

    category_dropdown = ft.Dropdown(
        label="Category",
        options=_build_category_options(categories_data),
        border_radius=theme.RADIUS,
        bgcolor="white",
        disabled=not categories_data,
    )
    account_dropdown = ft.Dropdown(
        label="Method",
        options=_build_account_options(accounts_data),
        border_radius=theme.RADIUS,
        bgcolor="white",
        disabled=not accounts_data,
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
        label="Notes",
        hint_text="Insert your notes here",
        multiline=True,
        min_lines=2,
        max_lines=3,
        border_radius=theme.RADIUS,
        bgcolor="white",
    )

    error_text = ft.Text("", color=theme.EXPENSE_COLOR)
    dialog: ft.AlertDialog | None = None

    def load_accounts():
        accounts = ctrl.get_user_accounts(user_id)
        account_dropdown.options = _build_account_options(accounts)
        account_dropdown.disabled = not accounts
        account_dropdown.value = accounts[0]["account_id"] if accounts else ""

    def load_categories(tx_type: str):
        categories = ctrl.get_user_categories(user_id, tx_type)
        category_dropdown.options = _build_category_options(categories)
        category_dropdown.disabled = not categories
        category_dropdown.value = categories[0]["category_id"] if categories else ""

    load_accounts()
    load_categories(tx_type_radio.value or "Expense")

    def on_type_change(_):
        load_categories(tx_type_radio.value or "Expense")
        page.update()

    tx_type_radio.on_change = on_type_change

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
        result = ctrl.add_transaction(
            user_id=user_id,
            tx_type=tx_type_radio.value or "Expense",
            amount_str=amount_value,
            category_id=category_dropdown.value or "",
            account_id=account_dropdown.value or "",
            date_str=date_field.value or "",
            time_str=time_field.value or "",
            note=note_field.value or "",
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
            # Tampilkan Notifikasi PERINGATAN (Merah)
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
                bgcolor=theme.EXPENSE_COLOR,  # Merah
                show_close_icon=True,
                duration=5000,  # Tampil lebih lama (5 detik)
            )
        else:
            # Tampilkan Notifikasi Sukses Biasa (Hijau)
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
            ft.Container(expand=2, content=date_field),  # date lebih lebar
            ft.Container(expand=1, content=time_field),  # time lebih kecil
        ],
        spacing=12,
    )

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
                        "Add Transactions",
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
            ft.ElevatedButton(
                "Submit",
                bgcolor=theme.PRIMARY_GREEN,
                color="white",
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                ),
                on_click=submit_clicked,
            ),
        ],
        actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    page.dialog = dialog
    dialog.open = True
    page.update()
