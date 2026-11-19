from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import Field, SQLModel


class ShoppingItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    qty: str = Field()
    checked: bool = Field(default=False)


class Recipe(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    ingredients: str = Field()
    instructions: str = Field()


engine = create_async_engine("sqlite+aiosqlite:///database.db")


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
