from __future__ import annotations

from typing import Optional

import flet as ft

from controllers.report_controller import ReportController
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
) -> ft.Container:
    """
    Kartu Kecil untuk Grid Kategori dengan Background Krem & Placeholder Gambar
    """

    # Placeholder Button (Kotak Tambah)
    if is_placeholder:
        return ft.Container(
            bgcolor="#D7C9B6",
            border_radius=theme.RADIUS,
            alignment=ft.alignment.center,
            content=ft.Icon(ft.icons.ADD, color="white", size=40),
            height=190,
            ink=True,
        )

    percent = 0.0
    if total_reference > 0:
        percent = spent / total_reference

    viz_percent = max(0.0, min(percent, 1.0))
    percent_text = f"{viz_percent * 100:.0f}%"

    # Logic Gambar
    if image_src and image_src != "default":
        icon_content = ft.Image(src=image_src, fit=ft.ImageFit.COVER, opacity=0.9)
    else:
        icon_content = ft.Icon(ft.icons.IMAGE, color="grey", size=30)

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
        content=ft.Column(
            [
                # Area Gambar
                ft.Container(
                    height=80,
                    bgcolor="#EAE0D5",
                    border_radius=8,
                    alignment=ft.alignment.center,
                    content=icon_content,
                    clip_behavior=ft.ClipBehavior.HARD_EDGE,
                    expand=True,
                ),
                ft.Container(height=5),
                ft.Text(
                    category_name,
                    weight=ft.FontWeight.BOLD,  # FIX: Gunakan Enum
                    color=theme.TEXT_DARK,
                    size=13,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                ft.Text(
                    f"Target: {theme.format_currency(total_reference)}",
                    size=10,
                    color="grey",
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                ft.Container(height=5),
                ft.ProgressBar(
                    value=viz_percent, color=color, bgcolor="#E0D5C2", height=6
                ),
                ft.Row(
                    [
                        ft.Text(
                            theme.format_currency(spent),
                            size=10,
                            color=theme.TEXT_DARK,
                            weight=ft.FontWeight.BOLD,  # FIX: Gunakan Enum
                        ),
                        ft.Text(
                            percent_text,
                            size=10,
                            weight=ft.FontWeight.BOLD,  # FIX: Gunakan Enum
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            ],
            spacing=2,
        ),
    )


def _section_container(title: str, content_control: ft.Control) -> ft.Container:
    """Wrapper Box Besar untuk Grid Kategori"""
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
    def reload_page():
        page.views.clear()
        page.go("/reports")
        page.update()

    controller = ReportController()
    response = controller.view_summary(user_id)

    if not response["success"]:
        return build_main_layout(
            page,
            user_id,
            "/reports",
            body=ft.Text(f"Error: {response['message']}", color=theme.EXPENSE_COLOR),
        )

    data = response["data"]
    stats = data.get("statistics", {})
    budget_info = data.get("budget_info", {})
    savings_info = data.get("savings_info", {})
    expense_cats = data.get("charts", {}).get("expense_by_category", [])

    # --- TAB 1: STATISTICS ---
    def _build_statistics_tab():
        income = stats.get("total_income", 0.0)
        expense = stats.get("total_expense", 0.0)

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

    # --- TAB 2: BUDGET ---
    def _build_budget_tab():
        monthly_budget = budget_info.get("monthly_budget", 0.0)
        total_expense = budget_info.get("total_expense", 0.0)
        category_budgets = budget_info.get("category_budgets", [])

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
            grid_items.append(
                ft.Container(
                    _category_grid_card(
                        b.category,
                        b.spent_amount,
                        b.limit_amount,
                        image_src=b.image_path,
                    ),
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                )
            )

        # Placeholder Add Budget
        grid_items.append(
            ft.Container(
                _category_grid_card("", 0, 0, is_placeholder=True),
                on_click=lambda _: open_add_item_dialog(
                    page, user_id, "budget", reload_page
                ),
                col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            )
        )

        budgets_section = _section_container(
            "Budgets Categories", ft.ResponsiveRow(controls=grid_items, run_spacing=20)
        )

        return ft.Column(
            [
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
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # --- TAB 3: SAVING GOALS ---
    def _build_saving_tab():
        total_target = savings_info.get("total_target", 0.0)
        total_current = savings_info.get("current_savings", 0.0)
        goals_list = savings_info.get("goals_list", [])

        progress = 0.0
        if total_target > 0:
            progress = total_current / total_target

        progress_label = f"Total Savings {theme.format_currency(total_current)} / {theme.format_currency(total_target)} ({progress * 100:.0f}%)"

        status_text = "YOUR SAVING IS ON TRACK"
        if progress < 0:
            status_text = "NEGATIVE BALANCE"

        grid_items = []
        for g in goals_list:
            grid_items.append(
                ft.Container(
                    _category_grid_card(
                        g.name,
                        g.current_amount,
                        g.target_amount,
                        image_src=g.image_path,
                        color="#C8A165",
                    ),
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                )
            )

        # Placeholder Add Goal
        grid_items.append(
            ft.Container(
                _category_grid_card("", 0, 0, is_placeholder=True),
                on_click=lambda _: open_add_item_dialog(
                    page, user_id, "goal", reload_page
                ),
                col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            )
        )

        goals_section = _section_container(
            "Saving Goals", ft.ResponsiveRow(controls=grid_items, run_spacing=20)
        )

        return ft.Column(
            [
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
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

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
        icon=ft.icons.ADD,
        bgcolor=theme.PRIMARY_GREEN,
        on_click=on_fab_click,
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
