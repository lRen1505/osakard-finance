"""ORM registry shared by the API and offline workers without loading credentials."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
