from fastapi import FastAPI
from app.endpoints.book_chapter_verse import book_router

app = FastAPI()

app.include_router(book_router)
