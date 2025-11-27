from __future__ import annotations

from typing import Any, Dict, List

import flet as ft

from controllers.transaction_controller import TransactionController
from models.database import db
from views import theme
from views.add_transaction_dialog import open_add_transaction_dialog
from views.main_layout import build_main_layout


def _count_user_transactions(user_id: str) -> int:
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT COUNT(*) FROM transactions
            WHERE user_id = ?
            """,
            (user_id,),
        )
        row = cursor.fetchone()
        return int(row[0] or 0)
    finally:
        conn.close()


def build_transactions_view(page: ft.Page, user_id: str) -> ft.View:
    controller = TransactionController()
    limit = 14
    current_page = {"value": 1}
    search_query = {"value": ""}
    sort_choice = {"value": "date"}

    pagination_label = ft.Text("")
    prev_btn = ft.IconButton(ft.icons.KEYBOARD_ARROW_LEFT)
    next_btn = ft.IconButton(ft.icons.KEYBOARD_ARROW_RIGHT)

    def apply_filter(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        filtered = list(data)
        if search_query["value"]:
            query = search_query["value"].lower()
            filtered = [
                d
                for d in data
                if query in d["transaction_id"].lower()
                or query in (d.get("category") or "").lower()
                or query in (d.get("note") or "").lower()
            ]
        if sort_choice["value"] == "amount":
            filtered.sort(key=lambda x: float(x.get("amount", 0) or 0), reverse=True)
        else:
            filtered.sort(
                key=lambda x: (x.get("date", ""), x.get("time", "")),
                reverse=True,
            )
        return filtered

    def build_id_cell(tx_id: str) -> ft.Control:
        text = ft.Text(tx_id, no_wrap=True)
        return ft.Container(
            width=120,
            padding=ft.padding.only(left=6, right=6),
            content=ft.Row([text], scroll=ft.ScrollMode.AUTO),
        )

    def build_amount_cell(amount: float) -> ft.Control:
        return ft.Container(
            padding=ft.padding.only(right=6),
            content=ft.Text(theme.format_currency(amount)),
        )

    def refresh_table():
        raw_dataset: List[Dict[str, Any]] = controller.get_user_transactions(
            user_id, limit=limit + 1, page=current_page["value"]
        )
        has_next = len(raw_dataset) > limit
        dataset = raw_dataset[:limit]
        filtered = apply_filter(dataset)

        rows: List[ft.Control] = []
        for d in filtered:
            amount = float(d.get("amount", 0) or 0)
            rows.append(
                ft.Container(
                    padding=ft.padding.symmetric(vertical=10, horizontal=10),
                    content=ft.Row(
                        [
                            build_id_cell(d["transaction_id"]),
                            ft.Container(expand=True, content=ft.Text(d["date"])),
                            ft.Container(expand=True, content=ft.Text(d["time"])),
                            ft.Container(
                                expand=True, content=ft.Text(d.get("category") or "")
                            ),
                            ft.Container(
                                expand=True, content=ft.Text(d.get("note") or "")
                            ),
                            ft.Container(
                                expand=True, content=ft.Text(d.get("method") or "")
                            ),
                            ft.Container(
                                expand=True,
                                content=ft.Text(
                                    d["type"],
                                    color=theme.EXPENSE_COLOR
                                    if d["type"] == "Expense"
                                    else theme.INCOME_COLOR,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                            ft.Container(
                                expand=True, content=build_amount_cell(amount)
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )
            )

        total_count = _count_user_transactions(user_id)
        shown_count = len(filtered)
        pagination_label.value = (
            f"Showing {shown_count} of {total_count} • Page {current_page['value']}"
        )

        prev_btn.disabled = current_page["value"] <= 1
        next_btn.disabled = (not has_next) or total_count == 0

        table_body.controls = rows
        empty_state.visible = total_count == 0
        table_body.visible = total_count > 0

        page.update()

    def _update_search(value: str):
        search_query["value"] = value or ""
        current_page["value"] = 1
        refresh_table()

    def _update_sort(value: str):
        sort_choice["value"] = value
        current_page["value"] = 1
        refresh_table()

    def goto_next(_):
        if next_btn.disabled:
            return
        current_page["value"] += 1
        refresh_table()

    def goto_prev(_):
        if prev_btn.disabled:
            return
        current_page["value"] -= 1
        refresh_table()

    search_field = ft.TextField(
        hint_text="Search transactions...",
        prefix_icon=ft.icons.SEARCH,
        border_radius=theme.RADIUS,
        bgcolor="white",
        on_change=lambda e: _update_search(e.control.value),
        expand=True,
    )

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

    add_btn = ft.FilledButton(
        "Add Transactions",
        icon=ft.icons.ADD,
        style=ft.ButtonStyle(
            bgcolor=theme.PRIMARY_GREEN,
            color="white",
            shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
        ),
        on_click=lambda _: open_add_transaction_dialog(page, user_id, refresh_table),
    )

    header = ft.Column(
        [
            ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text(
                                "Transactions",
                                size=42,
                                weight=ft.FontWeight.BOLD,
                                color=theme.DARK_GREEN,
                            ),
                            ft.Text(
                                "Expenses and incomes history",
                                color=theme.DARK_GREEN,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    add_btn,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Row(
                [
                    ft.Container(expand=2, content=search_field),
                    ft.Container(expand=1),
                    sort_dropdown,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.END,
                spacing=12,
            ),
        ],
        spacing=14,
    )

    prev_btn.on_click = goto_prev
    next_btn.on_click = goto_next

    pagination = ft.Row(
        [prev_btn, pagination_label, next_btn],
        alignment=ft.MainAxisAlignment.START,
        spacing=6,
    )

    header_cells = ft.Row(
        [
            ft.Container(
                width=120,
                padding=ft.padding.only(left=12, right=6),
                content=ft.Text("ID", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Date", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Time", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Category", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Note", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Method", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                content=ft.Text("Type", color="white", weight=ft.FontWeight.BOLD),
            ),
            ft.Container(
                expand=True,
                padding=ft.padding.only(right=12),
                content=ft.Text("Amount", color="white", weight=ft.FontWeight.BOLD),
            ),
        ],
        spacing=6,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    rounded_header = ft.Container(
        bgcolor=theme.MAROON,
        border_radius=ft.border_radius.only(
            top_left=theme.RADIUS, top_right=theme.RADIUS
        ),
        padding=ft.padding.symmetric(vertical=12, horizontal=6),
        content=header_cells,
    )

    table_body = ft.Column(spacing=0, expand=True)

    empty_state = ft.Container(
        expand=True,
        alignment=ft.alignment.center,
        content=ft.Text(
            "You have no transactions history yet",
            color="#6C5C4F",
            weight=ft.FontWeight.W_600,
        ),
        visible=False,
    )

    table_inner = ft.Container(
        bgcolor="#EFE7D8",
        border_radius=ft.border_radius.only(
            bottom_left=theme.RADIUS, bottom_right=theme.RADIUS
        ),
        expand=True,
        content=ft.Stack(
            [
                table_body,
                empty_state,
            ],
            expand=True,
        ),
    )

    table_card = theme.card_container(
        ft.Column([rounded_header, table_inner], spacing=0, expand=True),
        pagination,
        expand=True,
    )

    body = ft.Column(
        [
            header,
            ft.Container(content=table_card, expand=True),
        ],
        spacing=theme.GAP,
        expand=True,
    )

    refresh_table()
    return build_main_layout(page, user_id, "/transactions", body=body)
