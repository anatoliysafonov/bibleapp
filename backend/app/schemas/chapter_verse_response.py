from pydantic import BaseModel, ConfigDict

class ChapterResponseModel(BaseModel):
    chapter: list[str]


class VerseResponseModel(BaseModel):
    text: str



class MainpageBooksInfoResponseModel(BaseModel):
      model_config = ConfigDict(from_attributes=True) 

      id: int
      name: str
      short_name: str
      chapters_count: int
      testament: str

    
class AllBooksResposeModel(BaseModel):
    books: list[MainpageBooksInfoResponseModel]
    