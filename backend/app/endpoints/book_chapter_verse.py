from fastapi import APIRouter, Query, Depends, status, HTTPException

from sqlalchemy import select

from app.core.database import get_async_db
from app.models.verse import Verse
from app.models.book import Book
from app.schemas.chapter_verse_response import ChapterResponseModel, VerseResponseModel, AllBooksResposeModel, MainpageBooksInfoResponseModel

book_router = APIRouter(prefix = "/book")

@book_router.get("/", status_code=status.HTTP_200_OK, response_model=ChapterResponseModel)
async def get_chapter_text(
    book: int = Query(default=43, ge=1, le=66),
    chapter:int = Query(default=1, ge=1),
    session = Depends(get_async_db)
) -> ChapterResponseModel:
    code_start = int(book)*1_000_000 + int(chapter) * 1_000
    code_end = code_start + 1000

    query = select(Verse).where(Verse.code > code_start, Verse.code < code_end).order_by(Verse.code)
    result = await session.execute(query)
    verses = result.scalars().all()

    if not verses:
        raise HTTPException(
            status_code=404,
            detail="Chapter not found"
        )
    
    verses_list = [verse.text for verse in verses]
    return ChapterResponseModel(chapter=verses_list)


@book_router.get("/verse", status_code=status.HTTP_200_OK, response_model=VerseResponseModel)
async def get_verse_by_code(code: str = Query(), session = Depends(get_async_db)) -> VerseResponseModel: 
    query = select(Verse).where(Verse.code == int(code))
    result = await session.execute(query)
    verse = result.scalar_one_or_none()
    if verse is None:
        raise HTTPException(
            status_code=404,
            detail = "Verse not found"
        ) 
    return VerseResponseModel(text=verse.text)


@book_router.get("/books", status_code=status.HTTP_200_OK, response_model=AllBooksResposeModel)
async def get_all_books(async_session  = Depends(get_async_db)) -> AllBooksResposeModel:
    query = select(Book).order_by(Book.id)
    result = await async_session.execute(query)
    books = result.scalars().all()
    if not books:
        raise HTTPException(status_code=404, detail='Books not found')
    AllBooksInfo = []
    for book in books:
        data = MainpageBooksInfoResponseModel(
            id=book.id,
            name=book.name,
            short_name=book.short_name,
            chapters_count=book.chapters_count,
            testament="Старий Завіт" if book.id < 40 else "Новий Завіт"
        )
        AllBooksInfo.append(data)
    return AllBooksResposeModel(books=AllBooksInfo)