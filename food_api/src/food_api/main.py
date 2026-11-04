from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Session, select

from .models import ShoppingItem, create_db_and_tables, engine

app = FastAPI()

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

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

@app.delete("/items/{item_id}")
def delete_item(item_id: int, session: SessionDep):
    item = session.get(ShoppingItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Hero not found")
    session.delete(item)
    session.commit()
    return {"ok": True}
