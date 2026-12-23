from __future__ import annotations
import flet as ft
import shutil
import os
import time
import re
from typing import Dict, Optional
from models.goal_budget_model import GoalBudgetModel
from views import theme


def _format_amount(value: str) -> str:
    raw = re.sub(r"[^0-9]", "", value or "")
    if not raw:
        return ""
    return f"{int(raw):,}".replace(",", ".")


def open_add_item_dialog(
    page: ft.Page, user_id: str, item_type: str, on_success_reload
):
    """
    item_type: "budget" atau "goal"
    """
    is_budget = item_type == "budget"
    title_text = "Add Category Budget" if is_budget else "Add Saving Goal"
    name_label = (
        "Budget Name (e.g. Groceries)" if is_budget else "Goal Name (e.g. iPhone 15)"
    )

    name_field = ft.TextField(
        label=name_label,
        hint_text="Input name...",
        bgcolor="white",
        border_radius=theme.RADIUS,
        border_color=theme.PRIMARY_GREEN,
        text_size=14,
        content_padding=15,
    )

    amount_field = ft.TextField(
        label="Target Amount",
        prefix_text="Rp ",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor="white",
        border_radius=theme.RADIUS,
        border_color=theme.PRIMARY_GREEN,
        text_size=14,
        content_padding=15,
    )

    # Format saat fokus lepas: mengubah nilai di tiap ketikan membuat angka teracak
    amount_field.on_blur = (
        lambda e: setattr(amount_field, "value", _format_amount(e.control.value or ""))
        or page.update()
    )

    # State untuk gambar
    selected_image_state: Dict[str, Optional[str]] = {"path": None}

    def on_file_picked(e: ft.FilePickerResultEvent):
        if e.files:
            original_path = e.files[0].path
            upload_dir = os.path.join("img", "uploads")
            os.makedirs(upload_dir, exist_ok=True)

            file_name = f"img_{int(time.time())}_{e.files[0].name}"
            dest_path = os.path.join(upload_dir, file_name)

            try:
                shutil.copy(original_path, dest_path)
                relative_path_for_db = f"img/uploads/{file_name}"

                selected_image_state["path"] = relative_path_for_db
                img_control.src = relative_path_for_db
                img_control.visible = True
                icon_placeholder.visible = False
                upload_text.value = "Change Image"
                page.update()

            except Exception as ex:
                print(f"Error saving image: {ex}")

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)
    page.update()

    icon_placeholder = ft.Icon(
        ft.icons.ADD_PHOTO_ALTERNATE_OUTLINED, size=30, color=theme.PRIMARY_GREEN
    )
    img_control = ft.Image(
        src="",
        width=80,
        height=80,
        fit=ft.ImageFit.COVER,
        border_radius=10,
        visible=False,
    )

    image_preview_container = ft.Container(
        bgcolor="#EAE0D5",
        width=80,
        height=80,
        border_radius=10,
        alignment=ft.alignment.center,
        content=ft.Stack(
            [icon_placeholder, img_control], alignment=ft.alignment.center
        ),
        on_click=lambda _: file_picker.pick_files(
            allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg"]
        ),
        ink=True,
    )

    upload_text = ft.Text(
        "Upload Image", size=12, color=theme.PRIMARY_GREEN, weight=ft.FontWeight.BOLD
    )

    upload_container = ft.Column(
        [
            image_preview_container,
            ft.Container(
                content=upload_text,
                on_click=lambda _: file_picker.pick_files(
                    allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg"]
                ),
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5,
    )

    def close_dialog(e=None):
        dialog.open = False
        page.update()

    def submit(e):
        if not name_field.value:
            name_field.error_text = "Name is required"
            page.update()
            return

        try:
            raw_val = amount_field.value or "0"
            amount = float(raw_val.replace(".", ""))
        except ValueError:
            amount_field.error_text = "Invalid amount"
            page.update()
            return

        final_img = (
            selected_image_state["path"] if selected_image_state["path"] else "default"
        )

        success = False
        if is_budget:
            success = GoalBudgetModel.set_category_budget(
                user_id, name_field.value, amount, final_img
            )
        else:
            success = GoalBudgetModel.add_goal(
                user_id, name_field.value, amount, final_img
            )

        if success:
            dialog.open = False
            page.update()

            if on_success_reload:
                on_success_reload()

            page.snack_bar = ft.SnackBar(
                ft.Text("Data saved successfully!"), bgcolor=theme.PRIMARY_GREEN
            )
            page.snack_bar.open = True
            page.update()

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=theme.CREAM,
        shape=ft.RoundedRectangleBorder(radius=theme.RADIUS),
        content_padding=20,
        title=ft.Text(
            title_text, color=theme.TEXT_DARK, weight=ft.FontWeight.BOLD, size=18
        ),
        content=ft.Container(
            width=320,
            content=ft.Column(
                [
                    ft.Container(
                        content=upload_container, alignment=ft.alignment.center
                    ),
                    ft.Divider(height=10, color="transparent"),
                    name_field,
                    amount_field,
                ],
                tight=True,
                spacing=15,
            ),
        ),
        actions=[
            ft.TextButton(
                "Cancel",
                style=ft.ButtonStyle(color=theme.TEXT_DARK),
                on_click=close_dialog,
            ),
            ft.ElevatedButton(
                "Save",
                bgcolor=theme.PRIMARY_GREEN,
                color="white",
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=theme.RADIUS)
                ),
                on_click=submit,
            ),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    page.dialog = dialog
    dialog.open = True
    page.update()
