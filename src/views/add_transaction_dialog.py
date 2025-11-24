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
    return f"{int(raw):,}".replace(",", ".")


def open_add_transaction_dialog(page: ft.Page, user_id: str, on_success_reload):
    ctrl = TransactionController()
    accounts_data = ctrl.get_user_accounts(user_id)
    goals_data = GoalBudgetModel.get_goals(user_id)
    has_goals = len(goals_data) > 0

    # --- UI Components Setup ---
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

    amount_field = ft.TextField(
        label="Amount",
        prefix_text="Rp ",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor="white",
    )

    amount_field.on_change = (
        lambda e: setattr(amount_field, "value", _format_amount(e.control.value or ""))
        or page.update()
    )

    goal_options = [ft.dropdown.Option(key=g.goal_id, text=g.name) for g in goals_data]
    goal_dropdown = ft.Dropdown(
        label="Select Saving Goal",
        options=goal_options,
        bgcolor="white",
        visible=False,
        border_radius=theme.RADIUS,
    )

    no_goal_warning = ft.Container(
        content=ft.Text("⚠️ Anda belum memiliki Saving Goal.", color="red", size=12),
        visible=False,
        padding=10,
        bgcolor="#FFE5E5",
        border_radius=theme.RADIUS,
    )

    submit_btn = ft.ElevatedButton("Submit", bgcolor=theme.PRIMARY_GREEN, color="white")

    def on_category_change(e):
        if e.control.value == TransactionCategory.SAVINGS:
            goal_dropdown.visible = has_goals
            no_goal_warning.visible = not has_goals
            submit_btn.disabled = not has_goals
        else:
            goal_dropdown.visible = False
            no_goal_warning.visible = False
            submit_btn.disabled = False
        page.update()

    category_dropdown = ft.Dropdown(
        label="Category",
        options=[ft.dropdown.Option(c) for c in TransactionCategory.list()],
        bgcolor="white",
        value=TransactionCategory.FOOD,
        on_change=on_category_change,
    )

    account_dropdown = ft.Dropdown(
        label="Financial Account",
        options=[
            ft.dropdown.Option(key=a["account_id"], text=f"{a['name']} ({a['type']})")
            for a in accounts_data
        ],
        bgcolor="white",
        value=accounts_data[0]["account_id"] if accounts_data else "",
    )

    date_field = ft.TextField(
        label="Date", value=datetime.now().strftime("%Y-%m-%d"), dense=True, expand=2
    )
    time_field = ft.TextField(
        label="Time", value=datetime.now().strftime("%H:%M"), dense=True, expand=1
    )
    note_field = ft.TextField(
        label="Description", multiline=True, min_lines=2, bgcolor="white"
    )
    error_text = ft.Text("", color=theme.EXPENSE_COLOR)

    # --- Helper untuk Menampilkan Alert Dialog ---
    def _show_alert_dialog(alert_info: dict):
        message = alert_info["message"]

        # Tentukan Warna & Icon berdasarkan pesan (Info vs Warning)
        is_info = "INFO" in message

        # Default: Merah (Peringatan/Critical)
        icon_color = theme.EXPENSE_COLOR
        icon_icon = ft.icons.WARNING_ROUNDED
        title_text = "PERINGATAN ANGGARAN"

        if is_info:
            # Kuning/Orange (Info 50%)
            icon_color = "#E6A23C"
            icon_icon = ft.icons.INFO_ROUNDED
            title_text = "INFO ANGGARAN"

        # Membuat Dialog Alert (Popup Tengah)
        alert_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Column(
                [
                    ft.Icon(icon_icon, size=50, color=icon_color),
                    ft.Text(
                        title_text, weight=ft.FontWeight.BOLD, color=icon_color, size=18
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            content=ft.Container(
                content=ft.Text(
                    message,
                    text_align=ft.TextAlign.CENTER,
                    size=15,
                    color=theme.TEXT_DARK,
                ),
                padding=ft.padding.symmetric(horizontal=10),
                width=350,  # Lebar fix agar terlihat seperti card
            ),
            actions=[
                ft.ElevatedButton(
                    "Saya Mengerti",
                    style=ft.ButtonStyle(
                        bgcolor=icon_color,
                        color="white",
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.padding.symmetric(horizontal=20, vertical=15),
                    ),
                    on_click=lambda e: _close_alert(e, alert_dialog),
                )
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER,
            shape=ft.RoundedRectangleBorder(radius=16),
            bgcolor="white",
        )

        page.dialog = alert_dialog
        alert_dialog.open = True
        page.update()

    def _close_alert(e, dlg):
        dlg.open = False
        page.update()

    # --- Fungsi Submit ---
    def submit(e):
        raw_amt = amount_field.value or ""
        amt = raw_amt.replace(".", "")

        gid = (
            goal_dropdown.value
            if category_dropdown.value == TransactionCategory.SAVINGS
            else None
        )

        res = ctrl.add_transaction(
            user_id=user_id,
            tx_type=tx_type_radio.value or "Expense",
            amount_str=amt,
            category=category_dropdown.value or "Other",
            account_id=account_dropdown.value or "",
            date_str=date_field.value or "",
            time_str=time_field.value or "",
            note=note_field.value or "",
            goal_id=gid,
        )

        if res["success"]:
            # 1. Tutup Dialog Input Transaksi
            dialog.open = False
            page.update()

            # 2. Refresh Dashboard di background
            on_success_reload()

            # 3. Cek apakah ada Alert?
            alert_info = res.get("alert")

            if alert_info and alert_info.get("alert_triggered"):
                # JIKA ADA ALERT: Tampilkan Popup Tengah
                _show_alert_dialog(alert_info)
            else:
                # JIKA AMAN: Tampilkan SnackBar Sukses Biasa
                page.snack_bar = ft.SnackBar(
                    ft.Text("Transaksi berhasil disimpan!"), bgcolor=theme.PRIMARY_GREEN
                )
                page.snack_bar.open = True
                page.update()
        else:
            error_text.value = res["message"]
            page.update()

    submit_btn.on_click = submit

    # --- Main Transaction Dialog ---
    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=theme.CREAM,
        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
        content=ft.Container(
            width=400,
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
                    ft.Row([date_field, time_field]),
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
            ft.TextButton(
                "Cancel",
                on_click=lambda _: setattr(dialog, "open", False) or page.update(),
            ),
            submit_btn,
        ],
        actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )
    page.dialog = dialog
    dialog.open = True
    page.update()
