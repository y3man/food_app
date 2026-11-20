"""Recipes tab: list, detail read view, and create/edit view."""
import flet as ft
from food_web.http_client import api_get, api_post, api_patch, api_delete

_BORDER = ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE))


def build_recipes_tab(page: ft.Page):
    """Return (tab_content_widget, async refresh())."""

    status = ft.Text("", color=ft.Colors.RED_400, size=12)
    list_view = ft.ListView(expand=True, spacing=4, padding=8)

    # --- Detail fields ---
    det_name = ft.TextField(label="Name", border_radius=8)
    det_ingr = ft.TextField(
        label="Ingredients", multiline=True, min_lines=3, max_lines=6, border_radius=8,
    )
    det_inst = ft.TextField(
        label="Instructions", multiline=True, min_lines=4, max_lines=10, border_radius=8,
    )
    det_save_btn = ft.FilledButton("Save")
    det_cancel_btn = ft.OutlinedButton("Cancel")
    det_edit_btn = ft.FilledButton("Edit")
    det_back_btn = ft.TextButton("← Back")

    state = {"recipe": None, "is_new": False}

    detail_panel = ft.Column(
        controls=[
            ft.Row(controls=[det_back_btn]),
            det_name,
            det_ingr,
            det_inst,
            ft.Row(controls=[det_save_btn, det_cancel_btn, det_edit_btn]),
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        visible=False,
    )

    async def on_add_recipe(e):
        await open_new_recipe()

    async def on_refresh_click(e):
        await refresh()

    list_panel = ft.Column(
        controls=[
            ft.Container(
                content=ft.Row(controls=[
                    ft.FilledButton(
                        "Add Recipe", icon=ft.Icons.ADD,
                        on_click=on_add_recipe,
                    ),
                    ft.IconButton(
                        ft.Icons.REFRESH, tooltip="Refresh",
                        on_click=on_refresh_click,
                    ),
                ]),
                padding=ft.Padding.only(left=8, right=8, top=8, bottom=4),
            ),
            status,
            list_view,
        ],
        expand=True,
        spacing=0,
    )

    tab_content = ft.Stack(controls=[list_panel, detail_panel], expand=True)

    # --- Helpers ---

    def _set_read_only(read_only: bool):
        det_name.read_only = read_only
        det_ingr.read_only = read_only
        det_inst.read_only = read_only
        det_edit_btn.visible = read_only
        det_save_btn.visible = not read_only
        det_cancel_btn.visible = not read_only

    async def show_detail():
        list_panel.visible = False
        detail_panel.visible = True
        page.update()

    async def show_list():
        detail_panel.visible = False
        list_panel.visible = True
        page.update()

    # --- Data functions ---

    async def refresh():
        status.value = ""
        try:
            recipes = await api_get("/recipes/")
        except Exception as exc:
            status.value = f"Error: {exc}"
            page.update()
            return
        list_view.controls.clear()
        for r in recipes:
            list_view.controls.append(_recipe_row(r, page, status, refresh, open_recipe))
        page.update()

    async def open_recipe(recipe_id: int):
        try:
            recipe = await api_get(f"/recipes/{recipe_id}")
        except Exception as exc:
            status.value = f"Load failed: {exc}"
            page.update()
            return
        state["recipe"] = recipe
        state["is_new"] = False
        det_name.value = recipe["name"]
        det_ingr.value = recipe["ingredients"]
        det_inst.value = recipe["instructions"]
        _set_read_only(True)
        await show_detail()

    async def open_new_recipe():
        state["recipe"] = None
        state["is_new"] = True
        det_name.value = ""
        det_ingr.value = ""
        det_inst.value = ""
        _set_read_only(False)
        await show_detail()

    # --- Button handlers ---

    async def on_edit(e):
        _set_read_only(False)
        page.update()

    async def on_cancel(e):
        if state["is_new"]:
            await show_list()
            return
        recipe = state["recipe"]
        det_name.value = recipe["name"]
        det_ingr.value = recipe["ingredients"]
        det_inst.value = recipe["instructions"]
        _set_read_only(True)
        page.update()

    async def on_save(e):
        payload = {
            "name": det_name.value.strip(),
            "ingredients": det_ingr.value.strip(),
            "instructions": det_inst.value.strip(),
        }
        if not payload["name"]:
            status.value = "Name is required."
            page.update()
            return
        try:
            if state["is_new"]:
                created = await api_post("/recipes/", payload)
                state["recipe"] = created
                state["is_new"] = False
            else:
                updated = await api_patch(f"/recipes/{state['recipe']['id']}", payload)
                state["recipe"] = updated
            _set_read_only(True)
            status.value = ""
            await refresh()
        except Exception as exc:
            status.value = f"Save failed: {exc}"
        page.update()

    async def on_back(e):
        await show_list()
        await refresh()

    det_edit_btn.on_click = on_edit
    det_cancel_btn.on_click = on_cancel
    det_save_btn.on_click = on_save
    det_back_btn.on_click = on_back

    return tab_content, refresh


def _recipe_row(r: dict, page, status, refresh_fn, open_fn):
    async def on_view(e):
        await open_fn(r["id"])

    async def on_delete(e):
        try:
            await api_delete(f"/recipes/{r['id']}")
            await refresh_fn()
        except Exception as exc:
            status.value = f"Delete failed: {exc}"
            page.update()

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.TextButton(
                    r["name"], on_click=on_view,
                    style=ft.ButtonStyle(padding=0),
                ),
                ft.Container(expand=True),
                ft.IconButton(
                    ft.Icons.DELETE_OUTLINED, icon_size=18, tooltip="Delete",
                    icon_color=ft.Colors.RED_400, on_click=on_delete,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        border=_BORDER,
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
    )
