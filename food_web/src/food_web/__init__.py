"""Food Web – entry point."""

import flet as ft
from dotenv import load_dotenv

from food_web.chat_panel import build_chat_panel
from food_web.recipes_tab import build_recipes_tab
from food_web.shopping_tab import build_shopping_tab


def main() -> None:
    load_dotenv()
    ft.run(_flet_main, view=ft.AppView.WEB_BROWSER, port=8080)


async def _flet_main(page: ft.Page) -> None:
    page.title = "🍽️ Food App"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.padding = 0
    page.spacing = 0
    page.window.min_width = 900
    page.window.min_height = 600

    # Build right-side tabs
    shopping_content, refresh_shopping = build_shopping_tab(page)
    recipes_content, refresh_recipes = build_recipes_tab(page)

    async def on_agent_done():
        """Refresh both tabs after the agent completes a turn."""
        await refresh_shopping()
        await refresh_recipes()

    # Build left-side chat
    chat_widget = build_chat_panel(page, on_agent_done=on_agent_done)

    # Manual tab bar (Flet 1.x Tabs doesn't support per-tab content)
    tab_index = {"v": 0}
    shopping_content.visible = True
    recipes_content.visible = False

    tab_shopping_btn = ft.TextButton(
        "🛒 Shopping List",
        style=ft.ButtonStyle(color=ft.Colors.PRIMARY),
    )
    tab_recipes_btn = ft.TextButton(
        "📖 Recipes",
        style=ft.ButtonStyle(color=ft.Colors.ON_SURFACE_VARIANT),
    )

    async def switch_tab(idx: int):
        tab_index["v"] = idx
        shopping_content.visible = idx == 0
        recipes_content.visible = idx == 1
        tab_shopping_btn.style = ft.ButtonStyle(
            color=ft.Colors.PRIMARY if idx == 0 else ft.Colors.ON_SURFACE_VARIANT
        )
        tab_recipes_btn.style = ft.ButtonStyle(
            color=ft.Colors.PRIMARY if idx == 1 else ft.Colors.ON_SURFACE_VARIANT
        )
        page.update()

    async def on_shopping_click(e):
        await switch_tab(0)

    async def on_recipes_click(e):
        await switch_tab(1)

    tab_shopping_btn.on_click = on_shopping_click
    tab_recipes_btn.on_click = on_recipes_click

    right_panel = ft.Column(
        controls=[
            ft.Container(
                content=ft.Row(
                    controls=[tab_shopping_btn, tab_recipes_btn],
                    spacing=0,
                ),
                border=ft.Border(
                    bottom=ft.BorderSide(1, ft.Colors.with_opacity(0.15, ft.Colors.ON_SURFACE))
                ),
            ),
            ft.Stack(controls=[shopping_content, recipes_content], expand=True),
        ],
        expand=True,
        spacing=0,
    )

    page.add(
        ft.Row(
            controls=[
                # Left: chat panel
                ft.Container(
                    content=chat_widget,
                    expand=2,
                    border=ft.Border(
                        right=ft.BorderSide(1, ft.Colors.with_opacity(0.15, ft.Colors.ON_SURFACE))
                    ),
                ),
                # Right: manual tabs
                ft.Container(
                    content=right_panel,
                    expand=3,
                ),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )

    # Initial data load
    await refresh_shopping()
    await refresh_recipes()
