from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from .models import Recipe, ShoppingItem, create_db_and_tables, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.post("/items/")
async def create_shopping_item(item: ShoppingItem, session: SessionDep) -> ShoppingItem:
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


@app.get("/items/")
async def read_items(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> list[ShoppingItem]:
    result = await session.exec(select(ShoppingItem).offset(offset).limit(limit))
    return result.all()


@app.put("/items/{item_id}")
async def replace_item(item_id: int, item: ShoppingItem, session: SessionDep) -> ShoppingItem:
    stored_item = await session.get(ShoppingItem, item_id)
    if stored_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    item.id = item_id
    stored_item = await session.merge(item)
    await session.commit()
    await session.refresh(stored_item)
    return stored_item


@app.patch("/items/{item_id}")
async def update_item(item_id: int, item: ShoppingItem, session: SessionDep) -> ShoppingItem:
    stored_item = await session.get(ShoppingItem, item_id)
    if stored_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    update_data = item.model_dump(exclude_unset=True)
    stored_item.sqlmodel_update(update_data)
    session.add(stored_item)
    await session.commit()
    await session.refresh(stored_item)
    return stored_item


@app.delete("/items/{item_id}")
async def delete_item(item_id: int, session: SessionDep):
    item = await session.get(ShoppingItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    await session.delete(item)
    await session.commit()
    return {"ok": True}


@app.post("/recipes/")
async def create_recipe(recipe: Recipe, session: SessionDep) -> Recipe:
    session.add(recipe)
    await session.commit()
    await session.refresh(recipe)
    return recipe


@app.get("/recipes/")
async def read_recipes(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
    verbose: bool = False
) -> list[Recipe]:
    if verbose:
        result = await session.exec(select(Recipe).offset(offset).limit(limit))
        return result.all()
    result = await session.exec(select(Recipe.id, Recipe.name).offset(offset).limit(limit))
    return [Recipe(id=id, name=name) for id, name in result.all()]


@app.get("/recipes/{recipe_id}")
async def read_recipe(recipe_id: int, session: SessionDep) -> Recipe:
    recipe = await session.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@app.put("/recipes/{recipe_id}")
async def replace_recipe(recipe_id: int, recipe: Recipe, session: SessionDep) -> Recipe:
    stored_recipe = await session.get(Recipe, recipe_id)
    if stored_recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    recipe.id = recipe_id
    stored_recipe = await session.merge(recipe)
    await session.commit()
    await session.refresh(stored_recipe)
    return stored_recipe


@app.patch("/recipes/{recipe_id}")
async def update_recipe(recipe_id: int, recipe: Recipe, session: SessionDep) -> Recipe:
    stored_recipe = await session.get(Recipe, recipe_id)
    if stored_recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    update_data = recipe.model_dump(exclude_unset=True)
    stored_recipe.sqlmodel_update(update_data)
    session.add(stored_recipe)
    await session.commit()
    await session.refresh(stored_recipe)
    return stored_recipe


@app.delete("/recipes/{recipe_id}")
async def delete_recipe(recipe_id: int, session: SessionDep):
    recipe = await session.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    await session.delete(recipe)
    await session.commit()
    return {"ok": True}
