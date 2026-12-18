from pydantic import BaseModel


class Image(BaseModel):
    thumbnail: str
    highres: str

    def highres_image_link(self):
        thumbnail = self.thumbnail
        highres = self.highres  # link to astroexplorer

        file_id = highres.split("/")[-1]
        highres_file = file_id + "_hr.jpg"
        return "/".join(thumbnail.split("/")[:-1]) + "/" + highres_file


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
