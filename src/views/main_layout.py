from __future__ import annotations

from typing import Callable, Optional

import flet as ft

from views import theme


NavCallback = Callable[[str], None]

SIDEBAR_WIDTH = 150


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
    LOGO_SRC = "img/logo-brown.png"

    logo_image = ft.Image(
        src=LOGO_SRC,
        fit=ft.ImageFit.CONTAIN,
    )

    logo_block = ft.Container(
        alignment=ft.alignment.center_left,
        height=72,
        padding=ft.padding.only(left=2, right=2),
        content=logo_image,
    )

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
            "Reports",
            ft.icons.BAR_CHART_ROUNDED,
            "/reports",
            active_route,
            on_navigate,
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
        width=SIDEBAR_WIDTH,
        bgcolor=theme.LIGHT_CREAM,
        padding=20,
        border_radius=ft.border_radius.only(top_right=24, bottom_right=24),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Column(
            [
                logo_block,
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
    def on_nav(target: str):
        if target == "/logout":
            page.session.clear()
            page.client_storage.remove("remember_user_id")
            page.client_storage.remove("remember_session_id")
            page.go("/")
            return
        if target in ("/profile", "/support"):
            page.snack_bar = ft.SnackBar(
                ft.Text("This page is still under development.", color=theme.CREAM),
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
