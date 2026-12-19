from pydantic import BaseModel


class Image(BaseModel):
    thumbnail: str
    highres: str  # link to astroexplorer

    def file_id(self):
        return self.highres.split("/")[-1]

    def highres_image_link(self):
        highres_file = self.file_id() + "_hr.jpg"
        return "/".join(self.thumbnail.split("/")[:-1]) + "/" + highres_file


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
