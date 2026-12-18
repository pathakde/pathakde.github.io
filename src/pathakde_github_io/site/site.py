import frontmatter

from loguru import logger
from pydantic import BaseModel, Field

from pathakde_github_io.config import PROJECT_ROOT

from pydantic import BaseModel


class Publication(BaseModel):
    bibcode: str
    in_press: str = Field(default="")
    in_review: str = Field(default="")
    arxiv_html: str = Field(default="")

    def published(self):
        return not self.in_press and not self.in_review

def get_publications() -> list[Publication]:
    dir_path = PROJECT_ROOT / "_publications"

    publications = []
    for file in dir_path.glob("*.md"):
        metadata = frontmatter.load(file).metadata
        bibcode = metadata.get("bibcode")

        if not bibcode:
            raise Exception(f"{str(file)} missing bibcode from frontmatter")

        publications.append(
          Publication(**metadata)
        )
    return publications