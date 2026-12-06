from pydantic import BaseModel

class ChapterResponseModel(BaseModel):
    text: list[str]