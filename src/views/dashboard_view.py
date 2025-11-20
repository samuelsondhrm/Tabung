# src/views/dashboard_view.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import flet as ft

from controllers.profile_controller import ProfileController
from controllers.transaction_controller import TransactionController
from models.database import db
from views import theme
from views.add_transaction_dialog import open_add_transaction_dialog
from views.main_layout import build_main_layout


@dataclass
class Summary:
    income: float = 0.0
    expense: float = 0.0

    @property
    def balance(self) -> float:
        return self.income - self.expense

    @property
    def savings_rate(self) -> float:
        if self.income == 0:
            return 0.0
        return max(self.balance / self.income, 0)


def _load_summary(user_id: str) -> Summary:
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT type, SUM(amount) FROM transactions
            WHERE user_id = ?
            GROUP BY type
            """,
            (user_id,),
        )
        summary = Summary()
        for tx_type, total in cursor.fetchall():
            if tx_type == "Income":
                summary.income = total or 0
            else:
                summary.expense = total or 0
        return summary
    finally:
        conn.close()


def _period_selector(selected: str = "30d") -> ft.Row:
    chips = []
    for label in ["Today", "7d", "30d", "Custom"]:
        active = label == selected
        chips.append(
            ft.Container(
                content=ft.Text(
                    label,
                    weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                    color="white" if active else theme.TEXT_DARK,
                ),
                bgcolor=theme.PRIMARY_GREEN if active else "#E0D5C2",
                border_radius=30,
                padding=ft.padding.symmetric(8, 16),
            )
        )
    return ft.Row(chips, spacing=6)


def _metric_card(title: str, value: str, badge: str, badge_color: str) -> ft.Control:
    return theme.card_container(
        ft.Text(title, size=16, color=theme.TEXT_DARK),
        ft.Text(value, size=26, weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK),
        ft.Container(
            content=ft.Text(badge, color="white", size=12),
            bgcolor=badge_color,
            border_radius=20,
            padding=ft.padding.symmetric(6, 10),
        ),
        expand=True,
    )


def _build_recent_table(data: List[Dict[str, Any]]) -> ft.DataTable:
    rows = [
        ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(d["transaction_id"][:10])),
                ft.DataCell(ft.Text(d["date"])),
                ft.DataCell(ft.Text(d["time"])),
                ft.DataCell(ft.Text(d["category"])),
                ft.DataCell(ft.Text(d["note"] or "")),
                ft.DataCell(ft.Text(d["method"])),
                ft.DataCell(
                    ft.Text(
                        d["type"],
                        color=theme.EXPENSE_COLOR
                        if d["type"] == "Expense"
                        else theme.INCOME_COLOR,
                        weight=ft.FontWeight.BOLD,
                    )
                ),
                ft.DataCell(
                    ft.Text(
                        theme.format_currency(
                            float(d.get("amount", 0) or 0)  # ensure numeric for display
                        )
                    )
                ),
            ]
        )
        for d in data
    ]
    return ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Date")),
            ft.DataColumn(ft.Text("Time")),
            ft.DataColumn(ft.Text("Category")),
            ft.DataColumn(ft.Text("Note")),
            ft.DataColumn(ft.Text("Method")),
            ft.DataColumn(ft.Text("Type")),
            ft.DataColumn(ft.Text("Amount")),
        ],
        rows=rows,
        heading_row_color=theme.MAROON,
        column_spacing=20,
        heading_text_style=ft.TextStyle(color="white", weight=ft.FontWeight.BOLD),
    )


def build_dashboard_view(page: ft.Page, user_id: str) -> ft.View:
    tx_ctrl = TransactionController()
    profile_ctrl = ProfileController()

    summary = _load_summary(user_id)
    profile_result = profile_ctrl.get_profile_data(user_id)
    target = 0.0
    if profile_result.get("success"):
        profile = profile_result["data"]
        target = profile.target_savings or 0

    recent = tx_ctrl.get_user_transactions(user_id, limit=5, page=1)

    metric_cards = ft.ResponsiveRow(
        [
            ft.Container(
                content=_metric_card(
                    "Total Income",
                    theme.format_currency(summary.income),
                    "+5% vs last month",
                    theme.INCOME_COLOR,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Total Expense",
                    theme.format_currency(summary.expense),
                    "+3% vs last month",
                    theme.EXPENSE_COLOR,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Net Balance",
                    theme.format_currency(summary.balance),
                    "Balance",
                    theme.DARK_GREEN,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Savings Rate",
                    f"{summary.savings_rate * 100:.0f}%",
                    "healthy" if summary.savings_rate >= 0.2 else "need attention",
                    theme.PRIMARY_GREEN,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
        ],
        run_spacing=20,
    )

    progress = 0 if target == 0 else min(max(summary.balance / target, 0), 1)
    budget_card = theme.card_container(
        ft.Row(
            [
                ft.Column(
                    [
                        ft.Text("Budget Progress", weight=ft.FontWeight.BOLD),
                        ft.Text(
                            f"{theme.format_currency(summary.balance)} dari {theme.format_currency(target)}",
                            color=theme.TEXT_DARK,
                        ),
                    ]
                ),
                ft.Text(f"{progress * 100:.0f}%", size=24, weight=ft.FontWeight.BOLD),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        ft.ProgressBar(value=progress, bgcolor="#DDCFC3", color=theme.PRIMARY_GREEN),
    )

    def show_placeholder(message: str):
        page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=theme.MAROON)
        page.snack_bar.open = True
        page.update()

    quick_actions = ft.Row(
        [
            ft.ElevatedButton(
                "Add Transaction",
                icon=ft.icons.ADD,
                bgcolor=theme.PRIMARY_GREEN,
                color="white",
                on_click=lambda _: open_add_transaction_dialog(
                    page, user_id, lambda: page.go("/dashboard")
                ),
            ),
            ft.OutlinedButton(
                "New Category",
                icon=ft.icons.CATEGORY_OUTLINED,
                on_click=lambda _: show_placeholder(
                    "Gunakan halaman profile untuk menambah kategori."
                ),
            ),
            ft.OutlinedButton(
                "Update Target",
                icon=ft.icons.FLAG_OUTLINED,
                on_click=lambda _: show_placeholder(
                    "Atur target tabungan melalui modul profile."
                ),
            ),
        ],
        spacing=12,
    )

    table = ft.Container(
        content=_build_recent_table(recent),
        padding=20,
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        expand=True,
    )

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        "Dashboard",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Text("Tracker expenses overview", color=theme.TEXT_DARK),
                ]
            ),
            _period_selector("30d"),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    body = ft.Column(
        [
            metric_cards,
            budget_card,
            quick_actions,
            table,
        ],
        spacing=theme.GAP,
        expand=True,
    )

    fab = ft.FloatingActionButton(
        icon=ft.icons.ADD,
        bgcolor=theme.PRIMARY_GREEN,
        on_click=lambda _: open_add_transaction_dialog(
            page, user_id, lambda: page.go("/dashboard")
        ),
    )

    return build_main_layout(
        page, user_id, "/dashboard", body=body, header=header, fab=fab
    )
