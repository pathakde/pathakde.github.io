import frontmatter
import yaml
from pydantic import BaseModel, Field

from pathakde_github_io.config import PROJECT_ROOT

DATA_DIR = PROJECT_ROOT / "_data"
PUBS_DIR = DATA_DIR / "pubs"


class Publication(BaseModel):
    bibcode: str
    in_press: str = Field(default="")
    in_review: str = Field(default="")
    arxiv_html: str = Field(default="")

    def published(self):
        return not self.in_press and not self.in_review

    def data_dir(self):
        return PUBS_DIR / self.bibcode

    def has_downloaded_images(self) -> bool:
        # Define common image extensions (lowercase for normalization)
        image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}

        data_dir = self.data_dir()
        if not data_dir.is_dir():
            return False

        # Iterate through all files in the directory
        for file_path in data_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                return False  # Found an image, so it does have image files

        return True  # Iterated through all files and found no images

    def data_file(self):
        return self.data_dir() / "pub.yml"

    def has_data_file(self) -> bool:
        return self.data_file().is_file()


def get_publications() -> list[Publication]:
    dir_path = PROJECT_ROOT / "_publications"

    publications = []
    for file in dir_path.glob("*.md"):
        metadata = frontmatter.load(file).metadata
        bibcode = metadata.get("bibcode")

        if not bibcode:
            raise Exception(f"{str(file)} missing bibcode from frontmatter")

        publications.append(Publication(**metadata))
    return publications


class Figure(BaseModel):
    id: str
    url: str | None = None
    image_path: str | None = None
    figure_content: str | None = None
    caption: str


class DataFile(BaseModel):
    abstract: str
    figures: list[Figure]


def write_data_file(publication: Publication, data_file: DataFile):
    save_path = publication.data_file()
    save_path.parent.mkdir(parents=True, exist_ok=True)

    with open(save_path, "w", encoding="utf-8") as file:
        yaml.dump(
            data_file.model_dump(exclude_none=True),
            file,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
        )
