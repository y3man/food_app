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
async def get_current_shopping_list() -> str:
    """Retrieve all current items on the shopping list."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_URL}/items/")
            response.raise_for_status()
            items = response.json()

            if not items:
                return "The shopping list is currently empty."

            # Format the list nicely for the agent to read and reason about
            formatted_items = [
                f"- [{ 'x' if item.get('checked') else ' ' }] {item.get('name')} ({item.get('qty')}) [ID: {item.get('id')}]"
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

@mcp.tool()
async def create_recipe(name: str, ingredients: str, instructions: str) -> str:
    """Create a new recipe in the database.

    Args:
        name: The name of the recipe (e.g., 'Spaghetti Bolognese').
        ingredients: A description of the ingredients needed (e.g., '200g pasta, 100g ground beef, tomato sauce').
        instructions: Step-by-step cooking instructions.
    """
    payload = {
        "name": name,
        "ingredients": ingredients,
        "instructions": instructions,
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{API_URL}/recipes/", json=payload)
            response.raise_for_status()
            data = response.json()
            return f"Successfully created recipe '{data.get('name')}' with ID {data.get('id')}."
        except httpx.HTTPStatusError as e:
            return f"Failed to create recipe: {e.response.text}"
        except Exception as e:  # noqa: BLE001
            return f"Connection to backend failed: {e!s}"

@mcp.tool()
async def get_recipe_by_id(recipe_id: int) -> str:
    """Retrieve a single recipe by its ID, including full ingredients and instructions.

    Args:
        recipe_id: The unique ID of the recipe to retrieve.
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_URL}/recipes/{recipe_id}")
            response.raise_for_status()
            item = response.json()
            return (
                f"Recipe: {item.get('name')} [ID: {item.get('id')}]\n"
                f"Ingredients: {item.get('ingredients')}\n"
                f"Instructions: {item.get('instructions')}"
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return f"Recipe with ID {recipe_id} was not found."
            return f"Failed to retrieve recipe: {e.response.text}"
        except Exception as e:  # noqa: BLE001
            return f"Connection to backend failed: {e!s}"

@mcp.tool()
async def get_recipes(verbose: bool = False) -> str:
    """List all recipes from the database.
    
    Args:
        verbose: False - get only id and name, True - get everything, including instructions and ingredients
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_URL}/recipes/?verbose={verbose}")
            response.raise_for_status()
            recipes = response.json()

            if not recipes:
                return "There are no recipes in the database."

            # Format the list nicely for the agent to read and reason about
            if verbose:
                formatted_items = [
                    f"- {item.get('name')} [ID: {item.get('id')}]\n"
                    f"  Ingredients: {item.get('ingredients')}\n"
                    f"  Instructions: {item.get('instructions')}"
                    for item in recipes
                ]
            else:
                formatted_items = [
                    f"- {item.get('name')} [ID: {item.get('id')}]"
                    for item in recipes
                ]
            return "Recipe List:\n" + "\n".join(formatted_items)
        except Exception as e:  # noqa: BLE001
            return f"Error fetching recipes: {e!s}"

if __name__ == "__main__":
    mcp.run()
