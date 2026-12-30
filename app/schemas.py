"""Formato dos dados que a API aceita (validados pelo Pydantic).

Os limites são os mesmos de db/schema.sql. Assim, um valor grande demais é
recusado aqui com 422, em vez de virar erro 500 no banco.
"""
from pydantic import BaseModel, Field

MAX_INT = 2_147_483_647  # maior valor do tipo int no PostgreSQL


class Column(BaseModel):
    name: str = Field(max_length=100)
    data_type: str = Field(max_length=50)
    nullable: bool


class Dataset(BaseModel):
    id: int = Field(ge=1, le=MAX_INT)
    name: str = Field(max_length=100)
    description: str
    file_format: str = Field(max_length=10)
    source: str = Field(max_length=100)
    columns: list[Column]
    row_count: int = Field(ge=0, le=MAX_INT)
