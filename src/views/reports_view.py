from __future__ import annotations

from typing import Optional, Dict

import flet as ft

from controllers.report_controller import ReportController, ReportData
from models.goal_budget_model import GoalBudgetModel
from views import theme
from views.main_layout import build_main_layout
from views.add_transaction_dialog import open_add_transaction_dialog
from views.add_item_dialog import open_add_item_dialog


def _period_selector(selected: str = "30d") -> ft.Row:
    """Filter waktu di pojok kanan atas (Visual Only)"""
    chips = []
    for label in ["Today", "7d", "30d", "Custom"]:
        active = label == selected
        chips.append(
            ft.Container(
                content=ft.Text(
                    label,
                    weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                    color="white" if active else theme.TEXT_DARK,
                    size=12,
                ),
                bgcolor=theme.PRIMARY_GREEN if active else "#E0D5C2",
                border_radius=30,
                padding=ft.padding.symmetric(6, 16),
                ink=True,
            )
        )
    return ft.Row(chips, spacing=8)


def _statistics_card(
    title: str,
    main_value: str,
    icon: str = ft.icons.PIE_CHART,
) -> ft.Container:
    """
    Kartu Kiri: Statistik dengan layout ikon yang rapi.
    """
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
                ft.Container(expand=True),  # Spacer
                ft.Row(
                    [
                        # Ikon di kiri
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
                        # Tombol View More
                        ft.OutlinedButton(
                            "View more",
                            style=ft.ButtonStyle(
                                color=theme.TEXT_DARK,
                                side=ft.BorderSide(1, theme.TEXT_DARK),
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.padding.symmetric(0, 15),
                            ),
                            height=36,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=5,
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
    """
    Kartu Kanan: Budget/Savings dengan Progress Bar Pendek & Tombol di Kanan.
    """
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
                ft.Container(expand=True),  # Spacer
                # Label Info
                ft.Text(
                    sub_label,
                    size=11,
                    color=theme.TEXT_DARK,
                    weight=ft.FontWeight.W_500,
                ),
                # Baris Bawah: Progress Bar (Kiri) & Tombol (Kanan)
                ft.Row(
                    [
                        # Kolom Kiri: Progress Bar & Status Badge
                        ft.Column(
                            [
                                # Progress Bar dibatasi lebarnya
                                ft.Container(
                                    content=ft.ProgressBar(
                                        value=viz_progress,
                                        color=progress_color,
                                        bgcolor="#E0D5C2",
                                        height=8,
                                        border_radius=4,
                                    ),
                                    width=220,  # Lebar statis agar pendek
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
                        # Kolom Kanan: Tombol View More
                        ft.OutlinedButton(
                            "View more",
                            style=ft.ButtonStyle(
                                color=theme.TEXT_DARK,
                                side=ft.BorderSide(1, theme.TEXT_DARK),
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.padding.symmetric(0, 15),
                            ),
                            height=36,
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

    # Delete button (only if on_delete callback provided)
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
                        # Container Gambar
                        ft.Container(
                            height=80,
                            bgcolor="#EAE0D5",
                            border_radius=theme.RADIUS,
                            alignment=ft.alignment.center,
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                            content=icon_content,  # Konten gambar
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
                        # Container Gambar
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

    # Store data in mutable container so it can be refreshed
    data_container: Dict[str, Optional[ReportData]] = {"data": None}

    def load_data():
        response = controller.view_summary(user_id)
        if response["success"]:
            data_container["data"] = response["data"]
        return response

    def reload_page():
        page.go("/reports")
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
    expense_cats = data["charts"]["expense_by_category"]

    # --- TAB 1: STATISTICS ---
    def _build_statistics_tab():
        income = stats["total_income"]
        expense = stats["total_expense"]

        grid_items = []
        if expense_cats:
            for cat in expense_cats:
                grid_items.append(
                    ft.Container(
                        _category_grid_card(
                            cat["category"], cat["total"], expense or 1
                        ),
                        col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                    )
                )
        else:
            grid_items.append(
                ft.Container(
                    content=ft.Text(
                        "Belum ada pengeluaran.", italic=True, color="grey"
                    ),
                    padding=20,
                )
            )

        breakdown_section = _section_container(
            "Expense Breakdown", ft.ResponsiveRow(controls=grid_items, run_spacing=20)
        )

        return ft.Column(
            [
                ft.ResponsiveRow(
                    [
                        ft.Container(
                            _statistics_card(
                                "Total Income",
                                theme.format_currency(income),
                                icon=ft.icons.ARROW_UPWARD_ROUNDED,
                            ),
                            col={"sm": 12, "md": 6},
                        ),
                        ft.Container(
                            _statistics_card(
                                "Total Expense",
                                theme.format_currency(expense),
                                icon=ft.icons.ARROW_DOWNWARD_ROUNDED,
                            ),
                            col={"sm": 12, "md": 6},
                        ),
                    ],
                    run_spacing=20,
                ),
                ft.Divider(height=15, color="transparent"),
                breakdown_section,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # Create container for budgets that can be updated
    budget_container = ft.Column([], scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh_budget_tab():
        # Reload data from controller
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

        # Placeholder Add Budget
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

        # Update the container content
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
        # Initial load
        refresh_budget_tab()
        return budget_container

    # Create container for saving goals that can be updated
    saving_goals_container = ft.Column([], scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh_saving_tab():
        # Reload data from controller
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

        status_text = "YOUR SAVING IS ON TRACK"
        if progress < 0:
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

        # Placeholder Add Goal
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

        # Update the container content
        saving_goals_container.controls = [
            ft.ResponsiveRow(
                [
                    ft.Container(
                        _statistics_card(
                            "Monthly Saving Budget",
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
        # Initial load
        refresh_saving_tab()
        return saving_goals_container

    # --- MAIN LAYOUT ---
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
            _period_selector("Today"),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    tabs = ft.Tabs(
        selected_index=1,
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

    # Logic FAB agar cerdas
    def on_fab_click(e):
        idx = tabs.selected_index
        if idx == 1:  # Budget
            open_add_item_dialog(page, user_id, "budget", reload_page)
        elif idx == 2:  # Saving
            open_add_item_dialog(page, user_id, "goal", reload_page)
        else:  # Statistic
            open_add_transaction_dialog(page, user_id, reload_page)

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
