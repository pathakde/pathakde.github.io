from pydantic import BaseModel


class Image(BaseModel):
    thumbnail: str
    highres: str


class Figure(BaseModel):
    images: list[Image]


class GraphicsRes(BaseModel):
    figures: list[Figure]


class AbstractResResDoc(BaseModel):
    abstract: str


class AbstractResRes(BaseModel):
    docs: list[AbstractResResDoc]


class AbstractRes(BaseModel):
    response: AbstractResRes
