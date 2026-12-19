import frontmatter
from loguru import logger
from pydantic import BaseModel, Field

from pathakde_github_io.config import PROJECT_ROOT

DATA_DIR = PROJECT_ROOT / "_data"


class Publication(BaseModel):
    bibcode: str
    in_press: str = Field(default="")
    in_review: str = Field(default="")
    arxiv_html: str = Field(default="")

    def published(self):
        return not self.in_press and not self.in_review

    def data_dir(self):
        return DATA_DIR / "pubs" / self.bibcode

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
