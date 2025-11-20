from __future__ import annotations

from typing import Any, Dict, List

import flet as ft

from controllers.transaction_controller import TransactionController
from views import theme
from views.add_transaction_dialog import open_add_transaction_dialog
from views.main_layout import build_main_layout


def build_transactions_view(page: ft.Page, user_id: str) -> ft.View:
    controller = TransactionController()
    limit = 14
    current_page = {"value": 1}
    search_query = {"value": ""}
    sort_choice = {"value": "date"}

    table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("")),
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Date")),
            ft.DataColumn(ft.Text("Time")),
            ft.DataColumn(ft.Text("Category")),
            ft.DataColumn(ft.Text("Note")),
            ft.DataColumn(ft.Text("Method")),
            ft.DataColumn(ft.Text("Type")),
            ft.DataColumn(ft.Text("Amount")),
        ],
        rows=[],
        heading_row_color=theme.MAROON,
        heading_text_style=ft.TextStyle(color="white", weight=ft.FontWeight.BOLD),
        column_spacing=18,
    )

    pagination_label = ft.Text("")

    def apply_filter(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        filtered = list(data)
        if search_query["value"]:
            query = search_query["value"].lower()
            filtered = [
                d
                for d in data
                if query in d["transaction_id"].lower()
                or query in (d["category"] or "").lower()
                or query in (d["note"] or "").lower()
            ]
        if sort_choice["value"] == "amount":
            filtered.sort(key=lambda x: float(x.get("amount", 0) or 0), reverse=True)
        else:  # date
            filtered.sort(
                key=lambda x: (x.get("date", ""), x.get("time", "")),
                reverse=True,
            )
        return filtered

    def refresh_table():
        dataset: List[Dict[str, Any]] = controller.get_user_transactions(
            user_id, limit=limit, page=current_page["value"]
        )
        filtered = apply_filter(dataset)
        rows = []
        for d in filtered:
            amount = float(d.get("amount", 0) or 0)
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Checkbox(value=False)),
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
                            )
                        ),
                        ft.DataCell(ft.Text(theme.format_currency(amount))),
                    ]
                )
            )
        table.rows = rows
        pagination_label.value = (
            f"Showing {len(filtered)} of {limit} • Page {current_page['value']}"
        )
        page.update()

    search_field = ft.TextField(
        hint_text="Search transactions...",
        prefix_icon=ft.icons.SEARCH,
        border_radius=theme.RADIUS,
        bgcolor="white",
        on_change=lambda e: _update_search(e.value),
        width=300,
    )

    def _update_search(value: str):
        search_query["value"] = value or ""
        refresh_table()

    sort_dropdown = ft.Dropdown(
        label="Sort by",
        options=[
            ft.dropdown.Option("date", "Date"),
            ft.dropdown.Option("amount", "Amount"),
        ],
        value="date",
        on_change=lambda e: _update_sort(e.control.value),
        bgcolor="white",
        border_radius=theme.RADIUS,
        width=160,
    )

    def _update_sort(value: str):
        sort_choice["value"] = value
        refresh_table()

    def goto_next(_):
        current_page["value"] += 1
        refresh_table()

    def goto_prev(_):
        if current_page["value"] > 1:
            current_page["value"] -= 1
            refresh_table()

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        "Transactions",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Text("Expenses and incomes history", color=theme.TEXT_DARK),
                ]
            ),
            ft.Row(
                [
                    search_field,
                    sort_dropdown,
                    ft.FilledButton(
                        "+ Add Transactions",
                        icon=ft.icons.ADD,
                        style=ft.ButtonStyle(
                            bgcolor=theme.PRIMARY_GREEN,
                            color="white",
                            shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
                        ),
                        on_click=lambda _: open_add_transaction_dialog(
                            page, user_id, refresh_table
                        ),
                    ),
                ],
                spacing=12,
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    pagination = ft.Row(
        [
            ft.IconButton(ft.icons.KEYBOARD_ARROW_LEFT, on_click=goto_prev),
            pagination_label,
            ft.IconButton(ft.icons.KEYBOARD_ARROW_RIGHT, on_click=goto_next),
        ],
        alignment=ft.MainAxisAlignment.END,
    )

    body = ft.Column(
        [
            header,
            ft.Container(
                content=table,
                bgcolor=theme.CARD_BG,
                border_radius=theme.RADIUS,
                padding=20,
                expand=True,
            ),
            pagination,
        ],
        spacing=theme.GAP,
        expand=True,
    )

    refresh_table()
    return build_main_layout(page, user_id, "/transactions", body=body)
