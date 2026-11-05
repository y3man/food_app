from sqlmodel import Field, Session, SQLModel, create_engine


class ShoppingItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    qty: str = Field()
    checked: bool = Field(default=False)

class Recipe(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    ingredients: str = Field(index=True)
    instructions: str = Field()


sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
