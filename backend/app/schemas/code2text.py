from pydantic import BaseModel, ConfigDict

class Code2TextModel(BaseModel):
    book_name: str
    chapter: int
    verse: int


class BookInfoResponseModel(BaseModel):
    id: int
    name: str
    short_name: str
    chapters_count: int
    author: str | None
    place_written: str | None

    model_config = ConfigDict(from_attributes=True)
