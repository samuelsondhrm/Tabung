import flet as ft

PRIMARY_GREEN = "#004733"
DARK_GREEN = "#2D5F52"
CREAM = "#F5F1E8"
LIGHT_CREAM = "#E8E3D6"
MAROON = "#4A1616"
TEXT_DARK = "#2C1810"
INCOME_COLOR = "#0D9E6D"
EXPENSE_COLOR = "#E63946"
CARD_BG = "#FBF7EC"
SHADOW = ft.BoxShadow(
    spread_radius=0,
    blur_radius=18,
    color=ft.colors.with_opacity(0.2, "#1B1B1B"),
    offset=ft.Offset(0, 6),
)
RADIUS = 14
GAP = 16


def format_currency(value: float | int) -> str:
    # Format angka rupiah dengan ribuan dan koma dua digit
    try:
        return f"Rp{value:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    except (TypeError, ValueError):
        return "Rp0,00"


def card_container(*controls: ft.Control, expand: bool | int = False) -> ft.Container:
    # Reusable container for cards with padding, rounded corners, and drop shadow
    return ft.Container(
        content=ft.Column(list(controls), spacing=8),
        bgcolor=CARD_BG,
        border_radius=RADIUS,
        padding=20,
        expand=expand,
        shadow=SHADOW,
    )
