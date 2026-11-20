"""LLM chat panel using the food_agent (pydantic-ai + Ollama)."""
import flet as ft


def _msg_bubble(role: str, text: str) -> ft.Container:
    is_user = role == "user"
    return ft.Container(
        content=ft.Text(text, selectable=True, size=14),
        bgcolor=ft.Colors.PRIMARY_CONTAINER if is_user else ft.Colors.SURFACE_CONTAINER,
        border_radius=10,
        padding=10,
        margin=ft.Margin.only(
            left=60 if is_user else 0,
            right=0 if is_user else 60,
            bottom=4,
        ),
    )


def build_chat_panel(page: ft.Page, on_agent_done=None):
    """Return the chat column widget.

    on_agent_done: optional async callable() invoked after each agent turn
                   so the caller can refresh the shopping list / recipes.
    """
    chat_history: list = []          # pydantic-ai ModelMessage objects
    messages_col = ft.Column(
        controls=[],
        spacing=4,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        auto_scroll=True,
    )
    input_field = ft.TextField(
        hint_text="Ask the food agent…",
        expand=True,
        dense=True,
        border_radius=8,
        multiline=False,
        shift_enter=False,
    )
    send_btn = ft.IconButton(ft.Icons.SEND, tooltip="Send")
    status = ft.Text("", color=ft.Colors.RED_400, size=11)

    def _append(role: str, text: str):
        messages_col.controls.append(_msg_bubble(role, text))

    async def send(e):
        text = input_field.value.strip()
        if not text:
            return
        input_field.value = ""
        input_field.disabled = True
        send_btn.disabled = True
        status.value = "⏳ Thinking…"
        page.update()

        _append("user", text)
        page.update()

        try:
            from food_web.agent import build_agent  # noqa: PLC0415
            agent = build_agent()
            result = await agent.run(text, message_history=chat_history)
            chat_history.extend(result.all_messages())
            _append("assistant", result.output)
            status.value = ""
            if on_agent_done:
                await on_agent_done()
        except Exception as exc:
            status.value = f"Agent error: {exc}"
            _append("assistant", f"⚠️ {exc}")

        input_field.disabled = False
        send_btn.disabled = False
        page.update()
        input_field.focus()

    input_field.on_submit = send
    send_btn.on_click = send

    panel = ft.Column(
        controls=[
            ft.Container(
                content=ft.Text("🤖 Food Agent", weight=ft.FontWeight.BOLD, size=15),
                padding=ft.Padding.only(left=12, top=10, bottom=6),
            ),
            ft.Container(content=messages_col, expand=True, padding=8),
            status,
            ft.Container(
                content=ft.Row(controls=[input_field, send_btn]),
                padding=ft.Padding.only(left=8, right=8, bottom=8),
            ),
        ],
        expand=True,
        spacing=0,
    )
    return panel
