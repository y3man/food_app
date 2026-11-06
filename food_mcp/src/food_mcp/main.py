import os

import httpx
from mcp.server import MCPServer

mcp = MCPServer("Food MCP server")

API_URL = os.getenv("BACKEND_API_URL", "http://localhost:8000")

@mcp.tool()
async def add_shopping_item(item_name: str, quantity: str) -> str:
    """Add a new item to the shopping list via the FastAPI backend.

    Args:
        item_name: The name of the item (e.g., Bread).
        quantity: The amount or quantity description (e.g., '1 loaf', '500g').
    """

    payload = {
        "name": item_name,
        "qty": quantity
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{API_URL}/items/", json=payload)
            response.raise_for_status()
            data = response.json()
            return f"Successfully added {data.get('name')} to the list."
        except httpx.HTTPStatusError as e:
            return f"Failed to add itme: {e.response.text}"
        except Exception as e:  # noqa: BLE001
            return f"Connection to backend failed: {e!s}"

@mcp.tool()
async def get_current_shopping_list(user_id: int = 1) -> str:
    """Retrieve all current items on the user's shopping list."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_URL}/items/")
            response.raise_for_status()
            items = response.json()
            
            if not items:
                return "The shopping list is currently empty."
            
            # Format the list nicely for the agent to read and reason about
            formatted_items = [
                f"- [{ 'x' if item.get('checked') else ' ' }] {item.get('name')} ({item.get('quantity')}) [ID: {item.get('id')}]"
                for item in items
            ]
            return "Current Shopping List:\n" + "\n".join(formatted_items)
        except Exception as e:  # noqa: BLE001
            return f"Error fetching shopping list: {e!s}"

@mcp.tool()
async def delete_shopping_item(item_id: int) -> str:
    """Remove an item from the shopping list by its item ID."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.delete(f"{API_URL}/items/{item_id}")
            response.raise_for_status()
            return f"Successfully deleted item ID {item_id}."
        except Exception as e:  # noqa: BLE001
            return f"Failed to delete item: {e.response.text}"


if __name__ == "__main__":
    mcp.run()
