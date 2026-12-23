from __future__ import annotations

from typing import Optional, Dict, List, Any

import flet as ft

from controllers.report_controller import ReportController, ReportData
from models.goal_budget_model import GoalBudgetModel
from views import theme
from views.main_layout import build_main_layout
from views.add_transaction_dialog import open_add_transaction_dialog
from views.add_item_dialog import open_add_item_dialog


def _statistics_card(
    title: str,
    main_value: str,
    icon: str = ft.icons.PIE_CHART,
) -> ft.Container:
    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=24,
        shadow=theme.SHADOW,
        height=170,
        content=ft.Column(
            [
                ft.Text(title, size=12, color=theme.TEXT_DARK),
                ft.Text(
                    main_value,
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                ),
                ft.Container(expand=True),
                ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Container(
                                    content=ft.Icon(icon, color="white", size=24),
                                    bgcolor=theme.MAROON,
                                    padding=10,
                                    border_radius=12,
                                    width=48,
                                    height=48,
                                    alignment=ft.alignment.center,
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            "Statistics",
                                            weight=ft.FontWeight.BOLD,
                                            color=theme.TEXT_DARK,
                                            size=14,
                                        ),
                                        ft.Text(
                                            "Monitor expenses",
                                            size=10,
                                            color="grey",
                                        ),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=12,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=5,
        ),
    )


def _modern_stat_card(
    title: str,
    main_value: str,
    icon: str,
    badge_text: str = "",
    badge_color: str = theme.PRIMARY_GREEN,
    show_badge: bool = False,
) -> ft.Container:
    """Modern statistics card with optional badge"""
    badge = None
    if show_badge and badge_text:
        badge = ft.Container(
            content=ft.Text(
                badge_text,
                size=10,
                weight=ft.FontWeight.BOLD,
                color="white",
            ),
            bgcolor=badge_color,
            padding=ft.padding.symmetric(6, 10),
            border_radius=20,
        )

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=20,
        shadow=theme.SHADOW,
        height=140,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, color=theme.TEXT_DARK, size=18),
                        ft.Text(
                            title,
                            size=12,
                            color=theme.TEXT_DARK,
                            weight=ft.FontWeight.W_500,
                        ),
                    ],
                    spacing=6,
                ),
                ft.Container(height=10),
                ft.Text(
                    main_value,
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                ),
                ft.Container(expand=True),
                badge if badge else ft.Container(height=0),
            ],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _create_pie_chart(expense_data: List[Any]) -> ft.Container:
    """Create a donut chart for expense breakdown"""
    if not expense_data:
        return ft.Container(
            content=ft.Text("No data available", color="grey"),
            alignment=ft.alignment.center,
            height=180,
        )

    chart_sections = []
    colors = [
        "#5C8374",
        "#93B1A6",
        "#B8C5B8",
        "#D4DED4",
        "#A8B8A8",
    ]

    for idx, item in enumerate(expense_data[:5]):
        chart_sections.append(
            ft.PieChartSection(
                value=item["total"],
                color=colors[idx % len(colors)],
                radius=45,  # Ukuran lebih kecil
                border_side=ft.BorderSide(0, "transparent"),
            )
        )

    pie_chart = ft.PieChart(
        sections=chart_sections,
        sections_space=0,
        center_space_radius=40,
        expand=False,
    )

    return ft.Container(
        content=pie_chart,
        width=180,
        height=180,
        alignment=ft.alignment.center,
    )


def _create_category_list(expense_data: List[Any]) -> ft.Column:
    """Create category list with percentages"""
    if not expense_data:
        return ft.Column([ft.Text("No data", color="grey")])

    total = sum(item["total"] for item in expense_data)
    colors = ["#5C8374", "#93B1A6", "#B8C5B8", "#D4DED4", "#A8B8A8"]

    category_items = []
    for idx, item in enumerate(expense_data[:5]):
        percentage = (item["total"] / total * 100) if total > 0 else 0
        category_items.append(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Container(
                            width=14,
                            height=14,
                            bgcolor=colors[idx % len(colors)],
                            border_radius=7,
                        ),
                        ft.Text(
                            item["category"],
                            size=13,
                            color=theme.TEXT_DARK,
                            weight=ft.FontWeight.W_500,
                            expand=True,
                        ),
                        ft.Text(
                            f"{percentage:.0f}%",
                            size=14,
                            color=theme.TEXT_DARK,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    spacing=10,
                    alignment=ft.MainAxisAlignment.START,
                ),
                padding=ft.padding.symmetric(5, 0),
            )
        )

    return ft.Column(category_items, spacing=8)


def _create_expense_trend_chart(expense_data: List[Any]) -> ft.Container:
    """
    Create a line chart
    """
    if not expense_data:
        return ft.Container(
            bgcolor=theme.CARD_BG,
            border_radius=theme.RADIUS,
            padding=20,
            height=260,
            alignment=ft.alignment.center,
            content=ft.Text("No trend data available", color="grey", italic=True),
        )

    spots = []
    labels = []

    for i, item in enumerate(expense_data):
        amount = float(item["total"])
        category_name = item["category"]

        spots.append(
            ft.LineChartDataPoint(
                x=i,
                y=amount,
                tooltip=f"{category_name} | {theme.format_currency(amount)}",
            )
        )

        labels.append(
            ft.ChartAxisLabel(
                value=i,
                label=ft.Text(category_name[:3], size=9, color="#6C5C4F"),
            )
        )

    chart = ft.LineChart(
        data_series=[
            ft.LineChartData(
                data_points=spots,
                stroke_width=3,
                curved=True,
                color=theme.MAROON,
                stroke_cap_round=True,
                below_line_bgcolor=ft.colors.with_opacity(0, ft.colors.WHITE),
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
            title=ft.Text("Categories", size=10, color="#6C5C4F"),
        ),
        tooltip_bgcolor=theme.TEXT_DARK,
        border=ft.Border(
            bottom=ft.BorderSide(1, ft.colors.with_opacity(0.2, "grey")),
            left=ft.BorderSide(1, ft.colors.with_opacity(0.2, "grey")),
        ),
        expand=True,
    )

    chart_wrap = ft.Container(
        expand=True,
        padding=ft.padding.only(left=10, right=34, top=10, bottom=6),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=chart,
    )

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=20,
        shadow=theme.SHADOW,
        height=280,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.icons.SHOW_CHART, color=theme.TEXT_DARK, size=20),
                        ft.Text(
                            "Expense Trend",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=theme.TEXT_DARK,
                        ),
                    ],
                    spacing=8,
                ),
                ft.Container(height=5),
                ft.Container(
                    content=chart_wrap,
                    expand=True,
                ),
            ]
        ),
    )


def _create_dominant_category_card(expense_data: List[Any]) -> ft.Container:
    """Create the dominant category display card"""
    if not expense_data:
        return ft.Container(height=125)

    total = sum(item["total"] for item in expense_data)
    top_category = expense_data[0]
    percentage = (top_category["total"] / total * 100) if total > 0 else 0

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=20,
        shadow=theme.SHADOW,
        expand=True,
        content=ft.Column(
            [
                ft.Text(
                    "Category Dominance",
                    size=12,
                    color="grey",
                    weight=ft.FontWeight.W_500,
                ),
                ft.Container(expand=True),
                ft.Text(
                    top_category["category"],
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                ),
                ft.Row(
                    [
                        ft.Text(
                            f"{percentage:.0f}%",
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            color=theme.PRIMARY_GREEN,
                        ),
                        ft.Text(
                            "of expenses",
                            size=12,
                            color="grey",
                        ),
                    ],
                    spacing=3,
                ),
                ft.Container(expand=True),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _change_percent(current: float, previous: float) -> Optional[float]:
    """Percentage change against last month, None when last month has no data"""
    if previous <= 0:
        return None
    return (current - previous) / previous * 100


def _create_expense_comparison_card(change_percent: Optional[float]) -> ft.Container:
    """Create expense vs last month comparison card"""
    has_data = change_percent is not None
    change_percent = change_percent or 0

    arrow_icon = (
        ft.icons.ARROW_UPWARD if change_percent > 0 else ft.icons.ARROW_DOWNWARD
    )
    change_color = theme.EXPENSE_COLOR if change_percent > 0 else theme.PRIMARY_GREEN

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=20,
        shadow=theme.SHADOW,
        expand=True,
        content=ft.Column(
            [
                ft.Text(
                    "Expense vs Last Month",
                    size=12,
                    color="grey",
                    weight=ft.FontWeight.W_500,
                ),
                ft.Container(expand=True),
                ft.Row(
                    [
                        ft.Icon(
                            arrow_icon, color=change_color, size=24, visible=has_data
                        ),
                        ft.Text(
                            f"{abs(change_percent):.0f}%" if has_data else "-",
                            size=32,
                            weight=ft.FontWeight.BOLD,
                            color=change_color,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    spacing=5,
                ),
                ft.Text(
                    "compared to Last Month" if has_data else "No data for Last Month",
                    size=11,
                    color="grey",
                ),
                ft.Container(expand=True),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _target_progress_card(
    title: str,
    main_value: str,
    sub_label: str,
    progress_value: float,
    progress_color: str,
    status_text: str,
) -> ft.Container:
    viz_progress = max(0.0, min(progress_value, 1.0))

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=24,
        shadow=theme.SHADOW,
        height=170,
        content=ft.Column(
            [
                ft.Text(title, size=12, color=theme.TEXT_DARK),
                ft.Text(
                    main_value,
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=theme.TEXT_DARK,
                ),
                ft.Container(expand=True),
                ft.Text(
                    sub_label,
                    size=11,
                    color=theme.TEXT_DARK,
                    weight=ft.FontWeight.W_500,
                ),
                ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Container(
                                    content=ft.ProgressBar(
                                        value=viz_progress,
                                        color=progress_color,
                                        bgcolor="#E0D5C2",
                                        height=8,
                                        border_radius=4,
                                    ),
                                    width=220,
                                ),
                                ft.Container(
                                    content=ft.Text(
                                        status_text,
                                        size=9,
                                        color="white",
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    bgcolor=progress_color,
                                    padding=ft.padding.symmetric(4, 10),
                                    border_radius=30,
                                )
                                if status_text
                                else ft.Container(),
                            ],
                            spacing=8,
                            alignment=ft.MainAxisAlignment.END,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.END,
                ),
            ],
            spacing=4,
        ),
    )


def _category_grid_card(
    category_name: str,
    spent: float,
    total_reference: float,
    image_src: Optional[str] = None,
    color: str = theme.PRIMARY_GREEN,
    is_placeholder: bool = False,
    on_delete=None,
) -> ft.Container:
    if is_placeholder:
        return ft.Container(
            bgcolor="#D7C9B6",
            border_radius=theme.RADIUS,
            alignment=ft.alignment.center,
            content=ft.Icon(ft.icons.ADD, color="white", size=50),
            height=190,
            ink=True,
        )

    percent = 0.0
    if total_reference > 0:
        percent = spent / total_reference

    viz_percent = max(0.0, min(percent, 1.0))
    percent_text = f"{viz_percent * 100:.0f}%"

    target_src = (
        image_src if (image_src and image_src != "default") else "img/login-bg.png"
    )

    icon_content = ft.Image(
        src=target_src,
        fit=ft.ImageFit.COVER,
        opacity=1.0,
        expand=True,
        width=float("inf"),
    )

    delete_btn = None
    if on_delete:
        delete_btn = ft.Container(
            content=ft.IconButton(
                icon=ft.icons.CLOSE,
                icon_size=16,
                icon_color="white",
                bgcolor=theme.EXPENSE_COLOR,
                on_click=lambda _: on_delete(),
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    padding=4,
                ),
            ),
            alignment=ft.alignment.top_right,
            right=5,
            top=5,
        )

    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.RADIUS,
        padding=15,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=10,
            color=ft.colors.with_opacity(0.1, "#1B1B1B"),
            offset=ft.Offset(0, 4),
        ),
        height=190,
        clip_behavior=ft.ClipBehavior.NONE,
        content=ft.Stack(
            [
                ft.Column(
                    [
                        ft.Container(
                            height=80,
                            bgcolor="#EAE0D5",
                            border_radius=theme.RADIUS,
                            alignment=ft.alignment.center,
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                            content=icon_content,
                            expand=True,
                        ),
                        ft.Container(height=2),
                        ft.Text(
                            category_name,
                            weight=ft.FontWeight.BOLD,
                            color=theme.TEXT_DARK,
                            size=14,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            f"Target: {theme.format_currency(total_reference)}",
                            size=10,
                            color="grey",
                            max_lines=1,
                        ),
                        ft.Container(height=5),
                        ft.ProgressBar(
                            value=viz_percent,
                            color=color,
                            bgcolor="#E0D5C2",
                            height=6,
                            border_radius=3,
                        ),
                        ft.Row(
                            [
                                ft.Text(
                                    theme.format_currency(spent),
                                    size=10,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    percent_text, size=10, weight=ft.FontWeight.BOLD
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=2,
                ),
                delete_btn,
            ]
            if delete_btn
            else [
                ft.Column(
                    [
                        ft.Container(
                            height=80,
                            bgcolor="#EAE0D5",
                            border_radius=theme.RADIUS,
                            alignment=ft.alignment.center,
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                            content=icon_content,
                            expand=True,
                        ),
                        ft.Container(height=2),
                        ft.Text(
                            category_name,
                            weight=ft.FontWeight.BOLD,
                            color=theme.TEXT_DARK,
                            size=14,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            f"Target: {theme.format_currency(total_reference)}",
                            size=10,
                            color="grey",
                            max_lines=1,
                        ),
                        ft.Container(height=5),
                        ft.ProgressBar(
                            value=viz_percent,
                            color=color,
                            bgcolor="#E0D5C2",
                            height=6,
                            border_radius=3,
                        ),
                        ft.Row(
                            [
                                ft.Text(
                                    theme.format_currency(spent),
                                    size=10,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    percent_text, size=10, weight=ft.FontWeight.BOLD
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=2,
                ),
            ]
        ),
    )


def _section_container(title: str, content_control: ft.Control) -> ft.Container:
    return ft.Container(
        bgcolor="#EAE0D5",
        border_radius=theme.RADIUS,
        padding=25,
        content=ft.Column(
            [
                ft.Text(
                    title, size=18, weight=ft.FontWeight.BOLD, color=theme.TEXT_DARK
                ),
                ft.Divider(height=15, color="transparent"),
                content_control,
            ],
            spacing=0,
        ),
    )


def build_reports_view(page: ft.Page, user_id: str) -> ft.View:
    controller = ReportController()
    data_container: Dict[str, Optional[ReportData]] = {"data": None}

    def load_data():
        response = controller.view_summary(user_id)
        if response["success"]:
            data_container["data"] = response["data"]
        return response

    def reload_page():
        # page.go() ke route yang sama diabaikan Flet, jadi view dibangun ulang
        page.session.set("report_tab_index", tabs.selected_index)
        page.views[-1] = build_reports_view(page, user_id)
        page.update()

    response = load_data()
    if not response["success"]:
        return build_main_layout(
            page,
            user_id,
            "/reports",
            body=ft.Text(f"Error: {response['message']}", color=theme.EXPENSE_COLOR),
        )

    data = data_container["data"]
    if data is None:
        return build_main_layout(
            page,
            user_id,
            "/reports",
            body=ft.Text("Error: Unable to load data", color=theme.EXPENSE_COLOR),
        )

    stats = data["statistics"]
    previous = data["previous_statistics"]
    expense_cats = data["charts"]["expense_by_category"]

    def _build_statistics_tab():
        """Build modern statistics tab with enhanced visualizations"""
        income = stats["total_income"]
        expense = stats["total_expense"]
        net_balance = income - expense
        income_change = _change_percent(income, previous["total_income"])
        expense_change = _change_percent(expense, previous["total_expense"])

        savings_rate = 0
        if income > 0:
            savings_rate = (net_balance / income) * 100

        sorted_expenses = (
            sorted(expense_cats, key=lambda x: x["total"], reverse=True)
            if expense_cats
            else []
        )

        stats_row = ft.ResponsiveRow(
            [
                ft.Container(
                    _modern_stat_card(
                        "Total Income",
                        theme.format_currency(income),
                        ft.icons.TRENDING_UP,
                        badge_text=f"{income_change or 0:+.1f}%",
                        badge_color=theme.PRIMARY_GREEN
                        if (income_change or 0) >= 0
                        else theme.EXPENSE_COLOR,
                        show_badge=income_change is not None,
                    ),
                    col={"xs": 6, "md": 3},
                ),
                ft.Container(
                    _modern_stat_card(
                        "Total Expense",
                        theme.format_currency(expense),
                        ft.icons.TRENDING_DOWN,
                        badge_text=f"{expense_change or 0:+.1f}%",
                        badge_color=theme.EXPENSE_COLOR
                        if (expense_change or 0) > 0
                        else theme.PRIMARY_GREEN,
                        show_badge=expense_change is not None,
                    ),
                    col={"xs": 6, "md": 3},
                ),
                ft.Container(
                    _modern_stat_card(
                        "Net Balance",
                        theme.format_currency(net_balance),
                        ft.icons.ACCOUNT_BALANCE_WALLET,
                        badge_text="+ Positive" if net_balance >= 0 else "- Negative",
                        badge_color=theme.PRIMARY_GREEN
                        if net_balance >= 0
                        else theme.EXPENSE_COLOR,
                        show_badge=True,
                    ),
                    col={"xs": 6, "md": 3},
                ),
                ft.Container(
                    _modern_stat_card(
                        "Savings Rate",
                        f"{max(0, savings_rate):.0f}%",
                        ft.icons.SAVINGS,
                        show_badge=False,
                    ),
                    col={"xs": 6, "md": 3},
                ),
            ],
            run_spacing=10,
        )

        if sorted_expenses:
            breakdown_content = ft.ResponsiveRow(
                [
                    ft.Container(
                        content=_create_pie_chart(sorted_expenses),
                        col={"xs": 12, "lg": 5},
                        alignment=ft.alignment.center,
                    ),
                    ft.Container(
                        content=ft.Column(
                            [_create_category_list(sorted_expenses)],
                            scroll=ft.ScrollMode.AUTO,
                            height=160,
                        ),
                        col={"xs": 12, "lg": 7},
                        padding=ft.padding.only(top=10),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        else:
            breakdown_content = ft.Text(
                "No expense data yet.", italic=True, color="grey"
            )

        expense_breakdown_card = ft.Container(
            bgcolor="#EAE0D5",
            border_radius=theme.RADIUS,
            padding=20,
            content=ft.Column(
                [
                    ft.Text(
                        "Expense Breakdown",
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Divider(height=10, color="transparent"),
                    breakdown_content,
                ],
            ),
            height=280,
        )

        expense_breakdown_card = ft.Container(
            bgcolor="#EAE0D5",
            border_radius=theme.RADIUS,
            padding=20,
            content=ft.Column(
                [
                    ft.Text(
                        "Expense Breakdown",
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        color=theme.TEXT_DARK,
                    ),
                    ft.Divider(height=10, color="transparent"),
                    breakdown_content,
                ],
            ),
            height=280,
        )

        right_side_content = ft.Column(
            [
                ft.Container(
                    content=_create_dominant_category_card(sorted_expenses),
                    expand=True,
                ),
                ft.Container(
                    content=_create_expense_comparison_card(expense_change),
                    expand=True,
                ),
            ],
            spacing=10,
            height=280,
        )

        middle_row = ft.ResponsiveRow(
            [
                ft.Container(expense_breakdown_card, col={"xs": 12, "md": 8}),
                ft.Container(right_side_content, col={"xs": 12, "md": 4}),
            ],
            run_spacing=10,
        )

        trend_section = ft.Container(
            content=_create_expense_trend_chart(sorted_expenses),
            padding=ft.padding.only(top=5),
        )

        return ft.Column(
            [
                stats_row,
                ft.Container(height=5),
                middle_row,
                ft.Container(height=5),
                trend_section,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=10,
        )

    budget_container = ft.Column([], scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh_budget_tab():
        load_data()
        data = data_container["data"]
        if data is None:
            return
        budget_info = data["budget_info"]

        monthly_budget = budget_info["monthly_budget"]
        total_expense = budget_info["total_expense"]
        category_budgets = budget_info["category_budgets"]

        progress = 0.0
        if monthly_budget > 0:
            progress = total_expense / monthly_budget

        status_text = "YOUR BUDGET IS ON TRACK"
        status_color = theme.PRIMARY_GREEN

        if progress > 1.0:
            status_text = "BUDGET EXCEEDED"
            status_color = theme.EXPENSE_COLOR
        elif progress > 0.8:
            status_text = "WARNING: LIMIT NEAR"
            status_color = "orange"

        progress_label = f"Total: {theme.format_currency(total_expense)} / {theme.format_currency(monthly_budget)} ({progress * 100:.0f}%)"

        grid_items = []
        for b in category_budgets:

            def make_delete_budget(budget_id: str):
                def delete_handler():
                    if GoalBudgetModel.delete_budget(budget_id):
                        refresh_budget_tab()

                return delete_handler

            grid_items.append(
                ft.Container(
                    _category_grid_card(
                        b.category,
                        b.spent_amount,
                        b.limit_amount,
                        image_src=b.image_path,
                        on_delete=make_delete_budget(b.budget_id),
                    ),
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                )
            )

        grid_items.append(
            ft.Container(
                _category_grid_card("", 0, 0, is_placeholder=True),
                on_click=lambda _: open_add_item_dialog(
                    page, user_id, "budget", refresh_budget_tab
                ),
                col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            )
        )

        budgets_section = _section_container(
            "Budgets Categories", ft.ResponsiveRow(controls=grid_items, run_spacing=20)
        )

        budget_container.controls = [
            ft.ResponsiveRow(
                [
                    ft.Container(
                        _statistics_card(
                            "Monthly Expenses",
                            theme.format_currency(total_expense),
                            icon=ft.icons.MONEY_OFF,
                        ),
                        col={"md": 6},
                    ),
                    ft.Container(
                        _target_progress_card(
                            "Total Budget",
                            theme.format_currency(monthly_budget),
                            sub_label=progress_label,
                            progress_value=progress,
                            progress_color=status_color,
                            status_text=status_text,
                        ),
                        col={"md": 6},
                    ),
                ],
                run_spacing=20,
            ),
            ft.Divider(height=15, color="transparent"),
            budgets_section,
        ]
        page.update()

    def _build_budget_tab():
        refresh_budget_tab()
        return budget_container

    saving_goals_container = ft.Column([], scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh_saving_tab():
        load_data()
        data = data_container["data"]
        if data is None:
            return
        savings_info = data["savings_info"]

        total_target = savings_info["total_target"]
        total_current = savings_info["current_savings"]
        goals_list = savings_info["goals_list"]

        progress = 0.0
        if total_target > 0:
            progress = total_current / total_target

        progress_label = f"Total Savings {theme.format_currency(total_current)} / {theme.format_currency(total_target)} ({progress * 100:.0f}%)"

        # Aturan sama dengan ReportService.get_savings_progress
        status_text = "YOUR SAVING IS IN PROGRESS"
        if progress >= 1.0:
            status_text = "YOUR SAVING IS ON TRACK"
        elif progress < 0:
            status_text = "NEGATIVE BALANCE"

        grid_items = []
        for g in goals_list:

            def make_delete_goal(goal_id: str):
                def delete_handler():
                    if GoalBudgetModel.delete_goal(goal_id):
                        refresh_saving_tab()

                return delete_handler

            grid_items.append(
                ft.Container(
                    _category_grid_card(
                        g.name,
                        g.current_amount,
                        g.target_amount,
                        image_src=g.image_path,
                        color="#C8A165",
                        on_delete=make_delete_goal(g.goal_id),
                    ),
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                )
            )

        grid_items.append(
            ft.Container(
                _category_grid_card("", 0, 0, is_placeholder=True),
                on_click=lambda _: open_add_item_dialog(
                    page, user_id, "goal", refresh_saving_tab
                ),
                col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            )
        )

        goals_section = _section_container(
            "Saving Goals", ft.ResponsiveRow(controls=grid_items, run_spacing=20)
        )

        saving_goals_container.controls = [
            ft.ResponsiveRow(
                [
                    ft.Container(
                        _statistics_card(
                            "Total Savings",
                            theme.format_currency(max(0, total_current)),
                            icon=ft.icons.SAVINGS,
                        ),
                        col={"md": 6},
                    ),
                    ft.Container(
                        _target_progress_card(
                            "Total Saving Goals",
                            theme.format_currency(total_target),
                            sub_label=progress_label,
                            progress_value=progress,
                            progress_color="#C8A165",
                            status_text=status_text,
                        ),
                        col={"md": 6},
                    ),
                ],
                run_spacing=20,
            ),
            ft.Divider(height=15, color="transparent"),
            goals_section,
        ]
        page.update()

    def _build_saving_tab():
        refresh_saving_tab()
        return saving_goals_container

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
                ],
                spacing=2,
            ),
        ],
        alignment=ft.MainAxisAlignment.START,
    )

    selected_idx = 0
    if page.session.contains_key("report_tab_index"):
        try:
            val = page.session.get("report_tab_index")
            if val is not None:
                selected_idx = int(val)
            page.session.remove("report_tab_index")
        except Exception:
            pass

    tabs = ft.Tabs(
        selected_index=selected_idx,
        animation_duration=300,
        indicator_color=theme.PRIMARY_GREEN,
        label_color=theme.PRIMARY_GREEN,
        unselected_label_color=theme.TEXT_DARK,
        tabs=[
            ft.Tab(text="Statistics", content=_build_statistics_tab()),
            ft.Tab(text="Budget", content=_build_budget_tab()),
            ft.Tab(text="Saving Goals", content=_build_saving_tab()),
        ],
        expand=True,
    )

    fab = ft.FloatingActionButton(
        content=ft.Icon(ft.icons.ADD, color=theme.LIGHT_CREAM),
        bgcolor=theme.PRIMARY_GREEN,
        on_click=lambda _: open_add_transaction_dialog(page, user_id, reload_page),
    )

    body = ft.Column(
        [
            header,
            ft.Container(height=10),
            tabs,
        ],
        expand=True,
        spacing=10,
    )

    return build_main_layout(page, user_id, "/reports", body=body, fab=fab)
