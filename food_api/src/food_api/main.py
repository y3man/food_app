from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Session, select

from .models import Recipe, ShoppingItem, create_db_and_tables, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/items/")
async def create_shopping_item(item: ShoppingItem, session: SessionDep) -> ShoppingItem:
    session.add(item)
    session.commit()
    session.refresh(item)
    return item

@app.get("/items/")
async def read_items(session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100
) -> list[ShoppingItem]:
    items = session.exec(select(ShoppingItem).offset(offset).limit(limit)).all()
    return items

@app.patch("/items/{item_id}")
def update_item(item_id: int, item: ShoppingItem, session: SessionDep) -> ShoppingItem:
    stored_item = session.get(ShoppingItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    update_data = item.model_dump(exclude_unset=True)
    update_data["checked"] = update_data["checked"].lower() in ("true", "1", "t", "yes")
    stored_item.sqlmodel_update(update_data)
    session.add(stored_item)
    session.commit()
    session.refresh(stored_item)
    return stored_item

@app.delete("/items/{item_id}")
def delete_item(item_id: int, session: SessionDep):
    item = session.get(ShoppingItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return {"ok": True}

@app.post("/recipes/")
async def create_recipe(recipe: Recipe, session: SessionDep) -> Recipe:
    session.add(recipe)
    session.commit()
    session.refresh(recipe)
    return recipe

@app.get("/recipes/")
async def read_recipes(session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100
) -> list[ShoppingItem]:
    recipes = session.exec(select(Recipe).offset(offset).limit(limit)).all()
    return recipes

@app.delete("/recipe/{recipe_id}")
def delete_recipe(recipe_id: int, session: SessionDep):
    recipe = session.get(ShoppingItem, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    session.delete(recipe)
    session.commit()
    return {"ok": True}
