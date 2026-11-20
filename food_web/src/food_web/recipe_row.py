"""Recipe row widget helper."""
import flet as ft


async def _delete_recipe(recipe_id, delete_fn, refresh_fn, status, page):
    try:
        await delete_fn(f"/recipes/{recipe_id}")
        await refresh_fn()
    except Exception as exc:
        status.value = f"Delete failed: {exc}"
        page.update()


def make_recipe_row(r: dict, page, status, refresh_fn, open_fn) -> ft.Container:
    async def on_view(e):
        await open_fn(r["id"])

    async def on_delete(e):
        from food_web.app import _delete  # noqa: PLC0415
        await _delete_recipe(r["id"], _delete, refresh_fn, status, page)

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.TextButton(
                    r["name"],
                    on_click=on_view,
                    style=ft.ButtonStyle(padding=0),
                ),
                ft.Container(expand=True),
                ft.IconButton(
                    ft.Icons.DELETE_OUTLINED,
                    icon_size=18,
                    tooltip="Delete",
                    icon_color=ft.Colors.RED_400,
                    on_click=on_delete,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        border=ft.border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE)),
        border_radius=8,
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
    )
