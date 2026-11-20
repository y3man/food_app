"""Food Web – core HTTP helpers, agent bootstrap, and tab builders."""

import os
from pathlib import Path

import flet as ft
import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("BACKEND_API_URL", "http://localhost:8000")
_REPO_ROOT = Path(__file__).parent.parent.parent.parent
MCP_PATH = _REPO_ROOT / "food_mcp" / "src" / "food_mcp" / "main.py"


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

async def _get(path: str):
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{API_URL}{path}")
        r.raise_for_status()
        return r.json()


async def _post(path: str, payload: dict):
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{API_URL}{path}", json=payload)
        r.raise_for_status()
        return r.json()


async def _patch(path: str, payload: dict):
    async with httpx.AsyncClient() as client:
        r = await client.patch(f"{API_URL}{path}", json=payload)
        r.raise_for_status()
        return r.json()


async def _delete(path: str):
    async with httpx.AsyncClient() as client:
        r = await client.delete(f"{API_URL}{path}")
        r.raise_for_status()


# ---------------------------------------------------------------------------
# Agent (lazy singleton)
# ---------------------------------------------------------------------------

_agent = None


def _build_agent():
    global _agent
    if _agent is not None:
        return _agent
    from pydantic_ai import Agent
    from pydantic_ai.mcp import MCPToolset
    from pydantic_ai.models.ollama import OllamaModel
    from pydantic_ai.providers.ollama import OllamaProvider

    toolset = MCPToolset(MCP_PATH)
    model = OllamaModel(
        "qwen3.5",
        provider=OllamaProvider(base_url="http://localhost:11434/v1"),
    )
    _agent = Agent(model, toolsets=[toolset])
    return _agent


# ---------------------------------------------------------------------------
# Shopping list tab
# ---------------------------------------------------------------------------

def build_shopping_tab(page: ft.Page):
    """Return (tab_content_widget, refresh_coroutine)."""

    status = ft.Text("", color=ft.Colors.RED_400, size=12)
    list_view = ft.ListView(expand=True, spacing=4, padding=8)
    name_field = ft.TextField(label="Item name", expand=True, dense=True, border_radius=8)
    qty_field = ft.TextField(label="Qty", width=120, dense=True, border_radius=8)

    async def refresh():
        status.value = ""
        try:
            items = await _get("/items/")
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
            await _post("/items/", {"name": name, "qty": qty})
            name_field.value = ""
            qty_field.value = ""
            status.value = ""
            await refresh()
        except Exception as exc:
            status.value = f"Add failed: {exc}"
            page.update()

    name_field.on_submit = on_add
    qty_field.on_submit = on_add

    content = ft.Column(
        controls=[
            ft.Container(
                content=ft.Row(controls=[
                    name_field,
                    qty_field,
                    ft.FilledButton("Add", on_click=on_add),
                    ft.IconButton(
                        ft.Icons.REFRESH, tooltip="Refresh",
                        on_click=lambda _: page.run_task(refresh),
                    ),
                ]),
                padding=ft.padding.only(left=8, right=8, top=8, bottom=4),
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

    name_f = ft.TextField(value=item["name"], dense=True, expand=True,
                          border_radius=6, read_only=True, border=ft.InputBorder.NONE)
    qty_f = ft.TextField(value=item["qty"], dense=True, width=120,
                         border_radius=6, read_only=True, border=ft.InputBorder.NONE)
    edit_btn = ft.IconButton(ft.Icons.EDIT_OUTLINED, icon_size=18, tooltip="Edit")
    save_btn = ft.IconButton(ft.Icons.CHECK, icon_size=18, tooltip="Save", visible=False)
    cancel_btn = ft.IconButton(ft.Icons.CLOSE, icon_size=18, tooltip="Cancel", visible=False)
    del_btn = ft.IconButton(ft.Icons.DELETE_OUTLINED, icon_size=18, tooltip="Delete",
                            icon_color=ft.Colors.RED_400)
    checkbox = ft.Checkbox(value=item.get("checked", False), tooltip="Checked")

    async def toggle_checked(e):
        try:
            await _patch(f"/items/{item_id}", {
                "name": name_f.value, "qty": qty_f.value, "checked": checkbox.value,
            })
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
            await _patch(f"/items/{item_id}", {
                "name": name_f.value, "qty": qty_f.value, "checked": checkbox.value,
            })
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
            await _delete(f"/items/{item_id}")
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
        border=ft.border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE)),
        border_radius=8,
        padding=ft.padding.symmetric(horizontal=8, vertical=2),
    )


# ---------------------------------------------------------------------------
# Recipes tab
# ---------------------------------------------------------------------------

def build_recipes_tab(page: ft.Page):
    """Return (tab_content_widget, refresh_coroutine)."""

    status = ft.Text("", color=ft.Colors.RED_400, size=12)
    list_view = ft.ListView(expand=True, spacing=4, padding=8)

    det_name = ft.TextField(label="Name", border_radius=8)
    det_ingr = ft.TextField(label="Ingredients", multiline=True,
                            min_lines=3, max_lines=6, border_radius=8)
    det_inst = ft.TextField(label="Instructions", multiline=True,
                            min_lines=4, max_lines=10, border_radius=8)
    det_save_btn = ft.FilledButton("Save")
    det_cancel_btn = ft.OutlinedButton("Cancel")
    det_edit_btn = ft.FilledButton("Edit")
    det_back_btn = ft.TextButton("← Back")

    state = {"recipe": None, "is_new": False}

    detail_panel = ft.Column(
        controls=[
            ft.Row(controls=[det_back_btn]),
            det_name, det_ingr, det_inst,
            ft.Row(controls=[det_save_btn, det_cancel_btn, det_edit_btn]),
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        visible=False,
    )

    list_panel = ft.Column(
        controls=[
            ft.Container(
                content=ft.Row(controls=[
                    ft.FilledButton("Add Recipe", icon=ft.Icons.ADD,
                                   on_click=lambda _: page.run_task(open_new_recipe)),
                    ft.IconButton(ft.Icons.REFRESH, tooltip="Refresh",
                                  on_click=lambda _: page.run_task(refresh)),
                ]),
                padding=ft.padding.only(left=8, right=8, top=8, bottom=4),
            ),
            status,
            list_view,
        ],
        expand=True,
        spacing=0,
    )

    tab_content = ft.Stack(controls=[list_panel, detail_panel], expand=True)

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

    async def refresh():
        status.value = ""
        try:
            recipes = await _get("/recipes/")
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
            recipe = await _get(f"/recipes/{recipe_id}")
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
                created = await _post("/recipes/", payload)
                state["recipe"] = created
                state["is_new"] = False
            else:
                updated = await _patch(f"/recipes/{state['recipe']['id']}", payload)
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
            await _delete(f"/recipes/{r['id']}")
            await refresh_fn()
        except Exception as exc:
            status.value = f"Delete failed: {exc}"
            page.update()

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.TextButton(r["name"], on_click=on_view,
                              style=ft.ButtonStyle(padding=0)),
                ft.Container(expand=True),
                ft.IconButton(ft.Icons.DELETE_OUTLINED, icon_size=18, tooltip="Delete",
                              icon_color=ft.Colors.RED_400, on_click=on_delete),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        border=ft.border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE)),
        border_radius=8,
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
    )
