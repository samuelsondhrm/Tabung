from __future__ import annotations

from typing import Callable, Optional

import flet as ft

from views import theme


NavCallback = Callable[[str], None]


def _sidebar_nav_item(
    label: str,
    icon: str,
    route: str,
    active_route: str,
    on_click: NavCallback,
) -> ft.Control:
    is_active = route == active_route
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, color=theme.TEXT_DARK, size=20),
                ft.Text(label, weight=ft.FontWeight.W_600, color=theme.TEXT_DARK),
            ],
            spacing=12,
        ),
        bgcolor="#F9F4E7" if is_active else theme.LIGHT_CREAM,
        padding=ft.padding.symmetric(12, 14),
        border_radius=theme.RADIUS,
        ink=True,
        on_click=lambda _: on_click(route),
    )


def _sidebar_section(title: str, items: list[ft.Control]) -> ft.Column:
    return ft.Column(
        [
            ft.Text(title.upper(), size=11, color="#6C5C4F"),
            ft.Column(items, spacing=6),
        ],
        spacing=8,
    )


def build_sidebar(active_route: str, on_navigate: NavCallback) -> ft.Container:
    primary_items = [
        _sidebar_nav_item(
            "Dashboard",
            ft.icons.DASHBOARD_OUTLINED,
            "/dashboard",
            active_route,
            on_navigate,
        ),
        _sidebar_nav_item(
            "Transactions",
            ft.icons.RECEIPT_LONG_OUTLINED,
            "/transactions",
            active_route,
            on_navigate,
        ),
        _sidebar_nav_item(
            "Reports", ft.icons.BAR_CHART_ROUNDED, "/reports", active_route, on_navigate
        ),
    ]
    settings_items = [
        _sidebar_nav_item(
            "Profile", ft.icons.PERSON_OUTLINED, "/profile", active_route, on_navigate
        ),
        _sidebar_nav_item(
            "Support",
            ft.icons.HEADSET_MIC_OUTLINED,
            "/support",
            active_route,
            on_navigate,
        ),
        _sidebar_nav_item(
            "Logout", ft.icons.LOGOUT, "/logout", active_route, on_navigate
        ),
    ]

    return ft.Container(
        width=180,
        bgcolor=theme.LIGHT_CREAM,
        padding=20,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.icons.SAVINGS_ROUNDED, color=theme.MAROON, size=34),
                        ft.Column(
                            [
                                ft.Text(
                                    "Tabung",
                                    size=22,
                                    weight=ft.FontWeight.BOLD,
                                    color=theme.MAROON,
                                ),
                                ft.Text(
                                    "Tracker Budget dan Keuangan",
                                    size=12,
                                    color=theme.TEXT_DARK,
                                ),
                            ],
                            spacing=0,
                        ),
                    ]
                ),
                ft.Divider(),
                ft.Column(primary_items, spacing=8),
                ft.Divider(height=30),
                _sidebar_section("Settings", settings_items),
            ],
            alignment=ft.MainAxisAlignment.START,
            expand=True,
            spacing=18,
        ),
    )


def build_main_layout(
    page: ft.Page,
    user_id: str | None,
    active_route: str,
    body: ft.Control,
    *,
    header: Optional[ft.Control] = None,
    fab: Optional[ft.FloatingActionButton] = None,
) -> ft.View:
    """Wrap every page with shared sidebar and consistent spacing."""

    def on_nav(target: str):
        if target == "/logout":
            page.session.clear()
            page.go("/")
            return
        if target in ("/profile", "/support"):
            page.snack_bar = ft.SnackBar(
                ft.Text("Halaman ini masih dalam pengembangan.", color=theme.CREAM),
                bgcolor=theme.MAROON,
            )
            page.snack_bar.open = True
            page.update()
            return
        if target.startswith("/") and target != active_route:
            if not user_id and target not in ("/", "/register"):
                page.go("/")
            else:
                page.go(target)

    sidebar = build_sidebar(active_route, on_nav)
    main_area = ft.Container(
        bgcolor=theme.CREAM,
        padding=30,
        border_radius=ft.border_radius.only(top_left=30),
        expand=True,
        content=ft.Column(
            [
                header if header else ft.Container(),
                body,
            ],
            spacing=theme.GAP,
            expand=True,
        ),
    )

    view = ft.View(
        route=active_route,
        bgcolor=theme.CREAM,
        controls=[
            ft.ResponsiveRow(
                [
                    ft.Container(content=sidebar, col={"sm": 12, "md": 4, "lg": 3}),
                    ft.Container(content=main_area, col={"sm": 12, "md": 8, "lg": 9}),
                ],
                spacing=0,
                run_spacing=20,
                expand=True,
            )
        ],
    )
    view.floating_action_button = fab
    return view
