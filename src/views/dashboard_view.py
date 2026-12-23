from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from dateutil.relativedelta import relativedelta

import flet as ft

from controllers.transaction_controller import TransactionController
from controllers.alert_controller import AlertController
from models.database import db
from models.goal_budget_model import GoalBudgetModel
from views import theme
from views.add_transaction_dialog import open_add_transaction_dialog
from views.main_layout import build_main_layout

REPORTS_CARD_HEIGHT = 380
SIDE_CARD_HEIGHT = (REPORTS_CARD_HEIGHT - theme.GAP) / 2


@dataclass
class Summary:
    income: float = 0.0
    expense: float = 0.0

    @property
    def balance(self) -> float:
        return self.income - self.expense


def _get_month_str(dt: date) -> str:
    return dt.strftime("%Y-%m")


def _load_summary_by_month(user_id: str, month_str: str) -> Summary:
    """Mengambil summary berdasarkan string bulan 'YYYY-MM'"""
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT type, SUM(amount) 
            FROM transactions
            WHERE user_id = ?
              AND strftime('%Y-%m', date) = ?
            GROUP BY type
            """,
            (user_id, month_str),
        )
        summary = Summary()
        for tx_type, total in cursor.fetchall():
            if tx_type == "Income":
                summary.income = float(total or 0)
            else:
                summary.expense = float(total or 0)
        return summary
    finally:
        conn.close()


def _load_daily_expense_current_month(user_id: str) -> List[Tuple[date, float]]:
    current_month = datetime.now().strftime("%Y-%m")
    conn = db.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT date, SUM(amount)
            FROM transactions
            WHERE user_id = ?
              AND type = 'Expense'
              AND strftime('%Y-%m', date) = ?
            GROUP BY date
            ORDER BY date ASC
            """,
            (user_id, current_month),
        )
        rows = cursor.fetchall()
        by_date = {
            datetime.strptime(d, "%Y-%m-%d").date(): float(t or 0) for d, t in rows
        }

        today = date.today()
        start_of_month = today.replace(day=1)

        result: List[Tuple[date, float]] = []
        curr = start_of_month
        while curr <= today:
            result.append((curr, by_date.get(curr, 0.0)))
            curr += timedelta(days=1)

        return result
    finally:
        conn.close()


def _monthly_card(
    page: ft.Page,
    title: str,
    amount: float,
    delta_pct: Optional[float],
    is_income: bool,
    logo_src: str,
    description: str,
) -> ft.Container:
    has_delta = delta_pct is not None
    delta_pct = delta_pct or 0.0
    sign = "+" if delta_pct >= 0 else "-"
    pct_text = f"{sign}{abs(delta_pct) * 100:.1f}%"
    arrow_icon = ft.icons.ARROW_UPWARD if delta_pct >= 0 else ft.icons.ARROW_DOWNWARD

    is_good = delta_pct >= 0 if is_income else delta_pct <= 0
    badge_bg = theme.INCOME_COLOR if is_good else theme.EXPENSE_COLOR

    delta_badge = ft.Container(
        content=ft.Row(
            [
                ft.Icon(arrow_icon, size=12, color="white"),
                ft.Text(pct_text, size=11, color="white", weight=ft.FontWeight.BOLD),
            ],
            spacing=4,
            tight=True,
        ),
        bgcolor=badge_bg,
        border_radius=20,
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
        visible=has_delta,
    )

    logo_box_size = 52
    logo_box = ft.Container(
        width=logo_box_size,
        height=logo_box_size,
        border_radius=theme.RADIUS,
        bgcolor=theme.LIGHT_CREAM,
        alignment=ft.alignment.center,
        margin=ft.margin.only(right=8),
        content=ft.Image(src=logo_src, fit=ft.ImageFit.CONTAIN),
    )

    stats_text = ft.Column(
        [
            ft.Text(
                "Statistics",
                size=14,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT_DARK,
            ),
            ft.Text(
                description,
                size=12,
                color=theme.TEXT_DARK,
                opacity=0.7,
                max_lines=3,
            ),
        ],
        spacing=4,
        expand=True,
    )

    def go_reports(_):
        page.go("/reports")

    view_more_btn = ft.OutlinedButton(
        "View more",
        height=40,
        on_click=go_reports,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
            side=ft.BorderSide(color=theme.MAROON, width=1.2),
            color=theme.TEXT_DARK,
            padding=ft.padding.symmetric(vertical=10, horizontal=18),
        ),
    )

    return theme.card_container(
        ft.Row(
            [
                ft.Text(title, size=13, color=theme.TEXT_DARK, opacity=0.7),
                delta_badge,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        ft.Text(
            theme.format_currency(amount),
            size=28,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT_DARK,
        ),
        ft.Divider(height=1, color="#D9D2C3"),
        ft.Row(
            [logo_box, stats_text, view_more_btn],
            spacing=18,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=True,
    )


def _build_line_chart(
    daily_expenses: List[Tuple[date, float]],
    height: int = REPORTS_CARD_HEIGHT,
) -> ft.Container:
    if not daily_expenses:
        spots = []
        labels = []
    else:
        spots = [
            ft.LineChartDataPoint(
                x=i,
                y=amt,
                tooltip=f"{d.strftime('%d %b')} | {theme.format_currency(amt)}",
            )
            for i, (d, amt) in enumerate(daily_expenses)
        ]
        labels = [
            ft.ChartAxisLabel(
                value=i,
                label=ft.Text(d.strftime("%d"), size=9, color="#6C5C4F"),
            )
            for i, (d, _) in enumerate(daily_expenses)
            if i % 5 == 0
        ]

    chart = ft.LineChart(
        data_series=[
            ft.LineChartData(
                data_points=spots,
                stroke_width=3,
                curved=True,
                color=theme.MAROON,
            )
        ],
        min_y=0,
        left_axis=ft.ChartAxis(
            labels_size=36,
            title=ft.Text("Expense (Rp)", size=10, color="#6C5C4F"),
        ),
        bottom_axis=ft.ChartAxis(
            labels=labels,
            labels_size=20,
            title=ft.Text("This Month", size=10, color="#6C5C4F"),
        ),
        expand=True,
    )

    chart_wrap = ft.Container(
        expand=True,
        padding=ft.padding.only(left=10, right=34, top=6, bottom=6),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=chart,
    )

    inner_height = height - 60

    return ft.Container(
        height=height,
        expand=True,
        content=theme.card_container(
            ft.Text(
                "Reports", size=16, weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK
            ),
            ft.Container(
                height=inner_height, content=chart_wrap, alignment=ft.alignment.center
            ),
            expand=True,
        ),
    )


def _budget_overview_card(page: ft.Page, budgets_list: List[Any]) -> ft.Container:
    # REVISI: Tampilan breakdown per item

    manage_text = ft.Text("Manage", size=12, color="#6C5C4F", weight=ft.FontWeight.BOLD)

    def on_manage_hover(e: ft.HoverEvent):
        manage_text.style = ft.TextStyle(
            size=12,
            color="#6C5C4F",
            weight=ft.FontWeight.BOLD,
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
        )
        page.update()

    def go_budget(_):
        page.session.set("report_tab_index", 1)
        page.go("/reports")

    manage_link = ft.GestureDetector(
        on_tap=go_budget,
        on_hover=on_manage_hover,
        mouse_cursor=ft.MouseCursor.CLICK,
        content=ft.Container(
            padding=ft.padding.symmetric(horizontal=2, vertical=2),
            content=manage_text,
        ),
    )

    if not budgets_list:
        content = ft.Container(
            content=ft.Text(
                "No Budgets yet. Add one from Reports page.",
                color="#6C5C4F",
                size=12,
                text_align=ft.TextAlign.CENTER,
            ),
            alignment=ft.alignment.center,
            expand=True,
        )
    else:
        # Build Rows
        items = []
        # Tampilkan maksimal 3-4 item agar muat di card
        for b in budgets_list[:4]:
            limit = b.limit_amount or 1
            spent = b.spent_amount or 0
            pct = min(max(spent / limit, 0), 1.0)

            # Warna bar: Orange jika > 80%, Merah jika > 100%, Hijau default
            color = theme.PRIMARY_GREEN
            if pct >= 1.0:
                color = theme.EXPENSE_COLOR
            elif pct >= 0.8:
                color = "orange"

            items.append(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    b.category,
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=theme.TEXT_DARK,
                                    no_wrap=True,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    expand=True,
                                ),
                                ft.Text(
                                    f"{int(pct * 100)}%", size=12, color=theme.TEXT_DARK
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.ProgressBar(
                            value=pct,
                            color=color,
                            bgcolor="#DDCFC3",
                            height=5,
                            border_radius=3,
                        ),
                    ],
                    spacing=2,
                )
            )

        content = ft.Column(
            items,
            spacing=10,
            scroll=ft.ScrollMode.HIDDEN,
            expand=True,
        )

    return ft.Container(
        height=SIDE_CARD_HEIGHT,
        content=theme.card_container(
            ft.Row(
                [
                    ft.Text(
                        "Budgets", weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK
                    ),
                    manage_link,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            content,
            expand=False,
        ),
    )


def _savings_goals_card(page: ft.Page, goals_list: List[Any]) -> ft.Container:
    view_all_text = ft.Text(
        "View all", size=12, color="#6C5C4F", weight=ft.FontWeight.BOLD
    )

    def on_view_all_hover(e: ft.HoverEvent):
        view_all_text.style = ft.TextStyle(
            size=12,
            color="#6C5C4F",
            weight=ft.FontWeight.BOLD,
            decoration=ft.TextDecoration.UNDERLINE if e.data == "true" else None,
        )
        page.update()

    def go_goals(_):
        page.session.set("report_tab_index", 2)
        page.go("/reports")

    view_all_link = ft.GestureDetector(
        on_tap=go_goals,
        on_hover=on_view_all_hover,
        mouse_cursor=ft.MouseCursor.CLICK,
        content=ft.Container(
            padding=ft.padding.symmetric(horizontal=2, vertical=2),
            content=view_all_text,
        ),
    )

    if not goals_list:
        content = ft.Container(
            content=ft.Text(
                "No goals yet. Add one from Reports page.",
                color="#6C5C4F",
                size=12,
                text_align=ft.TextAlign.CENTER,
            ),
            alignment=ft.alignment.center,
            expand=True,
        )
    else:
        items = []
        for g in goals_list[:4]:
            target = g.target_amount or 1
            curr = g.current_amount or 0
            pct = min(max(curr / target, 0), 1.0)

            items.append(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    g.name,
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=theme.TEXT_DARK,
                                    no_wrap=True,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    expand=True,
                                ),
                                ft.Text(
                                    f"{int(pct * 100)}%", size=12, color=theme.TEXT_DARK
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.ProgressBar(
                            value=pct,
                            color="#C8A165",
                            bgcolor="#DDCFC3",
                            height=5,
                            border_radius=3,
                        ),
                    ],
                    spacing=2,
                )
            )

        content = ft.Column(
            items,
            spacing=10,
            scroll=ft.ScrollMode.HIDDEN,
            expand=True,
        )

    return ft.Container(
        height=SIDE_CARD_HEIGHT,
        content=theme.card_container(
            ft.Row(
                [
                    ft.Text(
                        "Savings Goals",
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    view_all_link,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            content,
            expand=False,
        ),
    )


def _build_recent_table(page: ft.Page, data: List[Dict[str, Any]]) -> ft.Container:
    headers = ["ID", "Date", "Time", "Category", "Note", "Method", "Type", "Amount"]

    header_row = ft.Container(
        bgcolor=theme.MAROON,
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=ft.border_radius.only(
            top_left=theme.RADIUS, top_right=theme.RADIUS
        ),
        content=ft.Row(
            [
                *[
                    ft.Container(
                        expand=1,
                        alignment=ft.alignment.center,
                        content=ft.Text(
                            h,
                            color="white",
                            weight=ft.FontWeight.BOLD,
                            size=12,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    )
                    for h in headers
                ],
                ft.Container(width=36),
            ],
            spacing=6,
        ),
    )

    def arrow_cell() -> ft.GestureDetector:
        icon_box = ft.Container(
            width=30,
            height=30,
            border_radius=15,
            alignment=ft.alignment.center,
            bgcolor="transparent",
            content=ft.Icon(ft.icons.CHEVRON_RIGHT, size=18, color=theme.TEXT_DARK),
        )

        def on_hover(e: ft.HoverEvent):
            icon_box.bgcolor = theme.LIGHT_CREAM if e.data == "true" else "transparent"
            page.update()

        return ft.GestureDetector(
            on_tap=lambda _: page.go("/transactions"),
            on_hover=on_hover,
            mouse_cursor=ft.MouseCursor.CLICK,
            content=icon_box,
        )

    rows_controls: List[ft.Control] = []
    for d in data:
        amount = float(d.get("amount", 0) or 0)
        ttype = d.get("type", "")
        type_color = theme.EXPENSE_COLOR if ttype == "Expense" else theme.INCOME_COLOR

        rows_controls.append(
            ft.Container(
                padding=ft.padding.symmetric(horizontal=14, vertical=10),
                bgcolor=theme.CARD_BG,
                content=ft.Row(
                    [
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["transaction_id"][:10], size=12),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["date"], size=12),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["time"], size=12),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["category"], size=12),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["note"] or "", size=12, max_lines=1),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(d["method"], size=12),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(
                                ttype,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color=type_color,
                            ),
                        ),
                        ft.Container(
                            expand=1,
                            alignment=ft.alignment.center,
                            content=ft.Text(theme.format_currency(amount), size=12),
                        ),
                        ft.Container(
                            width=36,
                            alignment=ft.alignment.center,
                            content=arrow_cell(),
                        ),
                    ],
                    spacing=6,
                ),
            )
        )

    rows_list = ft.ListView(
        controls=rows_controls,
        spacing=0,
        expand=True,
        auto_scroll=False,
    )

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        expand=True,
        content=ft.Column([header_row, rows_list], spacing=0, expand=True),
    )


def build_dashboard_view(page: ft.Page, user_id: str) -> ft.View:
    tx_ctrl = TransactionController()
    alert_ctrl = AlertController()

    today = datetime.now()
    last_month_date = today - relativedelta(months=1)

    current_month_str = today.strftime("%Y-%m")
    last_month_str = last_month_date.strftime("%Y-%m")

    curr_summary = _load_summary_by_month(user_id, current_month_str)
    prev_summary = _load_summary_by_month(user_id, last_month_str)
    daily_exp = _load_daily_expense_current_month(user_id)

    category_budgets = GoalBudgetModel.get_budgets(user_id)

    saving_goals = GoalBudgetModel.get_goals(user_id)

    alert_ctrl.check_budget_status(user_id)

    recent = tx_ctrl.get_user_transactions(user_id, limit=5, page=1)

    header = ft.Column(
        [
            ft.Text(
                "Dashboard",
                size=42,
                weight=ft.FontWeight.BOLD,
                color=theme.PRIMARY_GREEN,
            ),
            ft.Text(
                "Tracker Expenses overview (Current Month)",
                color=theme.DARK_GREEN,
            ),
        ],
        spacing=2,
    )

    def calculate_growth(curr: float, prev: float) -> Optional[float]:
        if prev == 0:
            return None
        return (curr - prev) / prev

    expense_delta = calculate_growth(curr_summary.expense, prev_summary.expense)
    income_delta = calculate_growth(curr_summary.income, prev_summary.income)

    metric_cards = ft.Row(
        [
            ft.Container(
                content=_monthly_card(
                    page=page,
                    title="Monthly Expenses",
                    amount=curr_summary.expense,
                    delta_pct=expense_delta,
                    is_income=False,
                    logo_src="img/expense-logo.png",
                    description="Seamlessly categorize and monitor your expenses compared to last month.",
                ),
                expand=True,
            ),
            ft.Container(
                content=_monthly_card(
                    page=page,
                    title="Monthly Income",
                    amount=curr_summary.income,
                    delta_pct=income_delta,
                    is_income=True,
                    logo_src="img/income-logo.png",
                    description="Easily monitor incoming from various sources compared to last month.",
                ),
                expand=True,
            ),
        ],
        spacing=theme.GAP,
    )

    main_grid = ft.Row(
        [
            ft.Container(content=_build_line_chart(daily_exp), expand=2),
            ft.Container(
                expand=1,
                content=ft.Column(
                    [
                        _budget_overview_card(page, category_budgets),
                        _savings_goals_card(page, saving_goals),
                    ],
                    spacing=theme.GAP,
                ),
            ),
        ],
        spacing=theme.GAP,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    table = _build_recent_table(page, recent)

    body = ft.Column(
        [
            metric_cards,
            main_grid,
            table,
        ],
        spacing=theme.GAP,
        expand=True,
        scroll=ft.ScrollMode.HIDDEN,
    )

    def reload_page():
        # page.go() ke route yang sama diabaikan Flet, jadi view dibangun ulang
        page.views[-1] = build_dashboard_view(page, user_id)
        page.update()

    fab = ft.FloatingActionButton(
        content=ft.Icon(ft.icons.ADD, color=theme.LIGHT_CREAM),
        bgcolor=theme.PRIMARY_GREEN,
        on_click=lambda _: open_add_transaction_dialog(page, user_id, reload_page),
    )

    return build_main_layout(
        page, user_id, "/dashboard", body=body, header=header, fab=fab
    )
