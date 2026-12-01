from pydantic import BaseModel

class ChapterResponseModel(BaseModel):
    chapter: list[str]


class VerseResponseModel(BaseModel):
    text: str