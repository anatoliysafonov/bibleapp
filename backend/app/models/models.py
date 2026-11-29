from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import BigInteger, TEXT

class Base(DeclarativeBase):
    pass

class Verse(Base):
    __tablename__ = "verses"

    code: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    text: Mapped[str] = mapped_column(TEXT, nullable=False)

    

