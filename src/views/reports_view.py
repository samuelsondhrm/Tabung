from __future__ import annotations

from typing import Dict, List, Tuple

import flet as ft

from models.database import db
from views import theme
from views.main_layout import build_main_layout


def _fetch_expense_breakdown(user_id: str) -> List[Tuple[str, float]]:
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT c.name, SUM(t.amount) total
            FROM transactions t
            JOIN categories c ON c.category_id = t.category_id
            WHERE t.user_id = ? AND t.type = 'Expense'
            GROUP BY c.category_id
            ORDER BY total DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()
    finally:
        conn.close()


def _fetch_totals(user_id: str) -> Dict[str, float]:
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
        totals = {"Income": 0.0, "Expense": 0.0}
        for tx_type, total in cursor.fetchall():
            totals[tx_type] = total or 0.0
        return totals
    finally:
        conn.close()


def _metric_card(
    title: str, amount: float, badge_text: str, badge_color: str
) -> ft.Control:
    return theme.card_container(
        ft.Row(
            [
                ft.Column(
                    [
                        ft.Text(
                            title, weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK
                        ),
                        ft.Text(
                            theme.format_currency(amount),
                            size=24,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ]
                ),
                ft.Container(
                    content=ft.Text(badge_text, color="white"),
                    bgcolor=badge_color,
                    padding=ft.padding.symmetric(4, 10),
                    border_radius=20,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        expand=True,
    )


def _breakdown_section(data: List[Tuple[str, float]]) -> ft.Control:
    total = sum(amount for _, amount in data) or 1
    legend = [
        ft.Row(
            [
                ft.Container(width=12, height=12, bgcolor="#6B8F71", border_radius=20),
                ft.Text(f"{name} – {amount / total * 100:.0f}%"),
            ]
        )
        for name, amount in data[:5]
    ]
    return theme.card_container(
        ft.Text("Expense Breakdown", weight=ft.FontWeight.BOLD),
        ft.Row(
            [
                ft.Container(
                    width=160,
                    height=160,
                    bgcolor="#DEE5D4",
                    border_radius=100,
                    alignment=ft.alignment.center,
                    content=ft.Text("Pie Chart", color=theme.TEXT_DARK),
                ),
                ft.Column(legend or [ft.Text("Belum ada data")]),
            ],
            spacing=30,
        ),
        expand=True,
    )


def _category_dominance(data: List[Tuple[str, float]]) -> ft.Control:
    if not data:
        return theme.card_container(
            ft.Text("Category Dominance"), ft.Text("Belum ada transaksi.")
        )
    name, amount = data[0]
    total = sum(a for _, a in data) or 1
    percentage = amount / total * 100
    return theme.card_container(
        ft.Text("Category Dominance", weight=ft.FontWeight.BOLD),
        ft.Text(name, size=32, weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK),
        ft.Text(f"{percentage:.0f}% of expenses", color=theme.TEXT_DARK),
    )


def _trend_section() -> ft.Control:
    return theme.card_container(
        ft.Text("Expense Trend", weight=ft.FontWeight.BOLD),
        ft.Container(
            height=200,
            bgcolor="#E7DFC6",
            border_radius=theme.RADIUS,
            alignment=ft.alignment.center,
            content=ft.Text("Line Chart Placeholder"),
        ),
    )


def _vs_section(totals: Dict[str, float]) -> ft.Control:
    income = totals.get("Income", 0)
    expense = totals.get("Expense", 0)
    diff = expense - income
    caption = "compared to income"
    color = theme.EXPENSE_COLOR if diff > 0 else theme.INCOME_COLOR
    return theme.card_container(
        ft.Text("Expense vs Income", weight=ft.FontWeight.BOLD),
        ft.Text(
            f"{(diff / (income or 1)) * 100:.0f}%",
            size=40,
            weight=ft.FontWeight.BOLD,
            color=color,
        ),
        ft.Text(caption),
    )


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


def build_reports_view(page: ft.Page, user_id: str) -> ft.View:
    totals = _fetch_totals(user_id)
    breakdown = _fetch_expense_breakdown(user_id)

    tab_param = None
    if page.route and "?" in page.route:
        try:
            tab_param = page.route.split("?", 1)[1]
        except Exception:
            tab_param = None

    selected_index = 0
    if tab_param:
        params = dict(
            part.split("=", 1) for part in tab_param.split("&") if "=" in part
        )
        tab_value = params.get("tab", "")
        if tab_value == "budget":
            selected_index = 1
        elif tab_value in ("saving_goals", "savings_goals"):
            selected_index = 2

    tabs = ft.Tabs(
        selected_index=selected_index,
        tabs=[
            ft.Tab(text="Statistics"),
            ft.Tab(text="Budget"),
            ft.Tab(text="Saving Goals"),
        ],
    )

    metric_row = ft.ResponsiveRow(
        [
            ft.Container(
                content=_metric_card(
                    "Total Income",
                    totals.get("Income", 0),
                    "+2% vs last month",
                    theme.INCOME_COLOR,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Total Expense",
                    totals.get("Expense", 0),
                    "+1% vs last month",
                    theme.EXPENSE_COLOR,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Net Balance",
                    totals.get("Income", 0) - totals.get("Expense", 0),
                    "Current",
                    theme.DARK_GREEN,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
            ft.Container(
                content=_metric_card(
                    "Savings Rate",
                    (totals.get("Income", 0) - totals.get("Expense", 0)),
                    "vs target",
                    theme.PRIMARY_GREEN,
                ),
                col={"sm": 12, "md": 6, "lg": 3},
            ),
        ],
        run_spacing=20,
    )

    charts_grid = ft.ResponsiveRow(
        [
            ft.Container(
                content=_breakdown_section(breakdown), col={"sm": 12, "md": 6}
            ),
            ft.Container(
                content=_category_dominance(breakdown), col={"sm": 12, "md": 6}
            ),
            ft.Container(content=_trend_section(), col={"sm": 12, "md": 6}),
            ft.Container(content=_vs_section(totals), col={"sm": 12, "md": 6}),
        ],
        run_spacing=20,
    )

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        "Reports",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Text("Finance report overview", color=theme.TEXT_DARK),
                ]
            ),
            _period_selector("30d"),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    fab = ft.FloatingActionButton(
        icon=ft.icons.ADD,
        bgcolor=theme.PRIMARY_GREEN,
        on_click=lambda _: page.go("/transactions"),
    )

    body = ft.Column(
        [
            header,
            tabs,
            metric_row,
            charts_grid,
        ],
        spacing=theme.GAP,
    )

    return build_main_layout(page, user_id, "/reports", body=body, fab=fab)
