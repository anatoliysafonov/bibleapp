from pydantic import BaseModel

class Code2TextModel(BaseModel):
    book_name: str
    chapter: int
    verse: int

    