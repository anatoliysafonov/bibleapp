from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.book import Book
from app.services.code2verse import code2verse
from app.schemas.code2text import Code2TextModel

async def code2name(code: int, async_session: AsyncSession) -> Code2TextModel | None:
    book_id, chapter, verse = code2verse(code)
    stmt = select(Book).where(Book.id == book_id)
    result = await async_session.execute(stmt)
    book = result.scalar_one_or_none()
    
    if book is None:
        return None

    return Code2TextModel(
        book_name = book.name,
        chapter = chapter,
        verse = verse
    )
    