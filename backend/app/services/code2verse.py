def code2verse(code: int) -> tuple[int, int, int]:
    book, rest = divmod(code, 1_000_000)  # книга і "розділ + вірш" разом
    chapter, verse = divmod(rest, 1_000)  # розділ і вірш
    return book, chapter, verse
