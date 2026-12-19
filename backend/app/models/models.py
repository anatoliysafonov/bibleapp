from datetime import datetime

from sqlalchemy import  INTEGER, SmallInteger, TEXT, VARCHAR, BIGINT, DateTime, func, BOOLEAN, text
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(SmallInteger, autoincrement=True, primary_key=True)
    name: Mapped[str] = mapped_column(TEXT, unique=True)
    author: Mapped[str] = mapped_column(TEXT, nullable=True)
    place_written: Mapped[str] = mapped_column(TEXT, nullable=True)
    short_name: Mapped[str] = mapped_column(VARCHAR(10), unique=True, nullable=True)
    chapters_count :Mapped[int] = mapped_column(SmallInteger, nullable=True)


class Verse(Base):
    __tablename__ = "verses"

    code: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=False)
    text: Mapped[str] = mapped_column(TEXT, nullable=False)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(INTEGER, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(TEXT, unique=True)
    password_hash: Mapped[str] = mapped_column(TEXT)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    is_active: Mapped[bool]= mapped_column (BOOLEAN, server_default=text("true"), nullable=False)
    token_version: Mapped[int] = mapped_column(INTEGER, nullable=False, server_default = text("1"))

