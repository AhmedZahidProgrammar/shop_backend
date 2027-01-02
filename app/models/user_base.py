from pydantic import EmailStr
from sqlmodel import Field, SQLModel


class UserBase(SQLModel):
    """Fields shared by the users table and the user API schemas.

    Not a table itself. User (app/models/users.py) and the schemas in
    app/schemas/users.py inherit from it, so these fields are defined once.
    """

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(index=True, unique=True, max_length=100)
