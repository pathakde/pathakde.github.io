import os

from dotenv import find_dotenv, load_dotenv
from loguru import logger
from natsort import natsorted

from pathakde_github_io.publications.ads import AdsClient
from pathakde_github_io.publications.arxiv import get_arxiv_html, parse_arxiv_html
from pathakde_github_io.publications.astro_explorer import get_caption
from pathakde_github_io.site.site import (
    DataFile,
    Figure,
    get_publications,
    write_data_file,
)

if not find_dotenv():
    logger.error(".env file is missing :(")
    raise Exception("missing .env file")
load_dotenv()

ADS_API_KEY = os.environ["ADS_API_KEY"]
if not ADS_API_KEY.strip():
    raise Exception("ADS_API_KEY is not set")

DOWNLOAD_FIGURES = os.environ.get("DOWNLOAD_FIGURES").lower() == "true"

ads_client = AdsClient(ADS_API_KEY)


def data_file_from_ads(bibcode: str):
    abstract = ads_client.get_abstract(bibcode)
    graphics = ads_client.get_graphics(bibcode)

    data_file_figures: list[Figure] = []
    for f in graphics.figures:
        for i in f.images:
            caption = get_caption(i)
            data_file_figures.append(
                Figure(
                    id=i.file_id(),
                    url=i.highres,
                    image_path=i.highres_image_link(),
                    caption=caption,
                )
            )
    data_file_figures = natsorted(data_file_figures, key=lambda f: f.url)

    return DataFile(abstract=abstract, figures=data_file_figures)


def data_file_from_arxiv(bibcode: str, arxiv_html: str):
    abstract = ads_client.get_abstract(bibcode)

    arxiv_html_content = get_arxiv_html(arxiv_html)
    arxiv_id = arxiv_html.split("/")[-1]
    arxiv_figures = parse_arxiv_html(arxiv_html_content, arxiv_id)

    data_file_figures: list[Figure] = []
    for f in arxiv_figures:
        data_file_figures.append(Figure(id=f.id, figure_content=f.content, caption=f.caption))

    return DataFile(abstract=abstract, figures=data_file_figures)


def main():
    for publication in get_publications():
        bibcode = publication.bibcode
        logger.debug(f"bibcode={bibcode}...start")

        try:
            if not publication.published():
                logger.debug(f"bibcode={bibcode} not published")
            else:
                if publication.arxiv_html:
                    logger.debug(f"getting figures from arxiv html instead...")

                    data_file = data_file_from_arxiv(bibcode, publication.arxiv_html)
                else:
                    data_file = data_file_from_ads(publication.bibcode)
                write_data_file(publication, data_file)
        except Exception as e:
            logger.exception(e)

        logger.debug(f"bibcode={bibcode}...done")


if __name__ == "__main__":
    main()
