from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import TEXT, SmallInteger, VARCHAR
from app.models.base import Base

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(SmallInteger, autoincrement=False, primary_key=True)
    name: Mapped[str] = mapped_column(TEXT, unique=True)
    short_name : Mapped[str] = mapped_column(VARCHAR(10), unique=True, nullable=False)
    chapters_count: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    author: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    place_written: Mapped[str | None] = mapped_column(TEXT, nullable=True)

