from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import Book
from app.schemas.code2text import BookInfoResponseModel

async def code2text(code: int, async_session: AsyncSession) -> BookInfoResponseModel:
    book_id, rest = divmod(code, 1_000_000)
    query = select(Book).where(Book.id == book_id)
    result = await async_session.execute(query)
    book = result.scalar_one_or_none()

    if book is None:
        return None
    
    return BookInfoResponseModel.model_validate(book)
