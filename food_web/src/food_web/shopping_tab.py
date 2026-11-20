"""Shopping list tab: add, check, inline-edit and delete items."""
import flet as ft
from food_web.http_client import api_get, api_patch, api_delete, api_post

_BORDER = ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE))


def build_shopping_tab(page: ft.Page):
    """Return (tab_content_widget, async refresh())."""

    status = ft.Text("", color=ft.Colors.RED_400, size=12)
    list_view = ft.ListView(expand=True, spacing=4, padding=8)
    name_field = ft.TextField(label="Item name", expand=True, dense=True, border_radius=8)
    qty_field = ft.TextField(label="Qty", width=120, dense=True, border_radius=8)

    async def refresh():
        status.value = ""
        try:
            items = await api_get("/items/")
        except Exception as exc:
            status.value = f"Error: {exc}"
            page.update()
            return
        list_view.controls.clear()
        for item in items:
            list_view.controls.append(_item_row(item, page, status, refresh))
        page.update()

    async def on_add(e):
        name = name_field.value.strip()
        qty = qty_field.value.strip()
        if not name or not qty:
            status.value = "Name and quantity are required."
            page.update()
            return
        try:
            await api_post("/items/", {"name": name, "qty": qty})
            name_field.value = ""
            qty_field.value = ""
            status.value = ""
            await refresh()
        except Exception as exc:
            status.value = f"Add failed: {exc}"
            page.update()

    async def on_refresh_click(e):
        await refresh()

    name_field.on_submit = on_add
    qty_field.on_submit = on_add

    content = ft.Column(
        controls=[
            ft.Container(
                content=ft.Row(controls=[
                    name_field,
                    qty_field,
                    ft.FilledButton("Add", on_click=on_add),
                    ft.IconButton(ft.Icons.REFRESH, tooltip="Refresh",
                                  on_click=on_refresh_click),
                ]),
                padding=ft.Padding.only(left=8, right=8, top=8, bottom=4),
            ),
            status,
            list_view,
        ],
        expand=True,
        spacing=0,
    )
    return content, refresh


def _item_row(item: dict, page, status, refresh_fn):
    item_id = item["id"]
    orig = {"name": item["name"], "qty": item["qty"]}

    name_f = ft.TextField(
        value=item["name"], dense=True, expand=True,
        border_radius=6, read_only=True, border=ft.InputBorder.NONE,
    )
    qty_f = ft.TextField(
        value=item["qty"], dense=True, width=120,
        border_radius=6, read_only=True, border=ft.InputBorder.NONE,
    )
    edit_btn = ft.IconButton(ft.Icons.EDIT_OUTLINED, icon_size=18, tooltip="Edit")
    save_btn = ft.IconButton(ft.Icons.CHECK, icon_size=18, tooltip="Save", visible=False)
    cancel_btn = ft.IconButton(ft.Icons.CLOSE, icon_size=18, tooltip="Cancel", visible=False)
    del_btn = ft.IconButton(
        ft.Icons.DELETE_OUTLINED, icon_size=18, tooltip="Delete",
        icon_color=ft.Colors.RED_400,
    )
    checkbox = ft.Checkbox(value=item.get("checked", False), tooltip="Checked")

    async def toggle_checked(e):
        try:
            await api_patch(f"/items/{item_id}",
                            {"name": name_f.value, "qty": qty_f.value,
                             "checked": checkbox.value})
        except Exception as exc:
            status.value = f"Update failed: {exc}"
            page.update()

    async def start_edit(e):
        name_f.read_only = False
        qty_f.read_only = False
        name_f.border = ft.InputBorder.OUTLINE
        qty_f.border = ft.InputBorder.OUTLINE
        edit_btn.visible = False
        save_btn.visible = True
        cancel_btn.visible = True
        page.update()

    async def cancel_edit(e):
        name_f.value = orig["name"]
        qty_f.value = orig["qty"]
        name_f.read_only = True
        qty_f.read_only = True
        name_f.border = ft.InputBorder.NONE
        qty_f.border = ft.InputBorder.NONE
        edit_btn.visible = True
        save_btn.visible = False
        cancel_btn.visible = False
        page.update()

    async def save_edit(e):
        try:
            await api_patch(f"/items/{item_id}",
                            {"name": name_f.value, "qty": qty_f.value,
                             "checked": checkbox.value})
            orig["name"] = name_f.value
            orig["qty"] = qty_f.value
            name_f.read_only = True
            qty_f.read_only = True
            name_f.border = ft.InputBorder.NONE
            qty_f.border = ft.InputBorder.NONE
            edit_btn.visible = True
            save_btn.visible = False
            cancel_btn.visible = False
            status.value = ""
        except Exception as exc:
            status.value = f"Save failed: {exc}"
        page.update()

    async def do_delete(e):
        try:
            await api_delete(f"/items/{item_id}")
            await refresh_fn()
        except Exception as exc:
            status.value = f"Delete failed: {exc}"
            page.update()

    checkbox.on_change = toggle_checked
    edit_btn.on_click = start_edit
    save_btn.on_click = save_edit
    cancel_btn.on_click = cancel_edit
    del_btn.on_click = do_delete

    return ft.Container(
        content=ft.Row(
            controls=[checkbox, name_f, qty_f, edit_btn, save_btn, cancel_btn, del_btn],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        border=_BORDER,
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
    )
