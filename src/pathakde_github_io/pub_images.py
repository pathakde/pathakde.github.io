import asyncio
import os
import time

import httpx2
from dotenv import find_dotenv, load_dotenv
from loguru import logger
from natsort import natsorted

from pathakde_github_io.publications.model import AdsFigure, AstroExplorerImage
from pathakde_github_io.publications.ads import AdsClient
from pathakde_github_io.publications.arxiv import get_arxiv_html, parse_arxiv_html
from pathakde_github_io.publications.astro_explorer import get_caption
from pathakde_github_io.site.site import (
    DataFile,
    Figure,
    Publication,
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


async def data_file_from_ads(
    ads_client: AdsClient, client: httpx2.AsyncClient, bibcode: str
):
    abstract, graphics = await  asyncio.gather(
        ads_client.get_abstract(bibcode),
        ads_client.get_graphics(bibcode),
    )

    data_file_figures: list[Figure] = []

    t1 = time.perf_counter()
    fig_coroutines = []
    async def fig_for_image(i: AstroExplorerImage):
        t1 = time.perf_counter()

        fig = Figure(
            id=i.file_id(),
            url=i.highres,
            image_path=i.highres_image_link(),
            caption=await get_caption(client, i),
        )
        elasped_ms = (1000 * (time.perf_counter() - t1))
        logger.debug(f"bibcode={bibcode} fig_for_image url={i.highres} elapsed={elasped_ms:.2f}ms")

        return fig

    for f in graphics.figures:
        for i in f.images:
            fig_coroutines.append(fig_for_image(i))
    data_file_figures = await asyncio.gather(*fig_coroutines)

    get_captions_elapsed_ms = (1000 * (time.perf_counter() - t1))
    logger.debug(f"bibcode={bibcode} get_captions_for_data_files elapsed={get_captions_elapsed_ms:.2f}ms")

    data_file_figures = natsorted(data_file_figures, key=lambda f: f.url)

    return DataFile(abstract=abstract, figures=data_file_figures)


async def data_file_from_arxiv(
    ads_client: AdsClient, client: httpx2.AsyncClient, bibcode: str, arxiv_html: str
):
    abstract, arxiv_html_content = await asyncio.gather(
        ads_client.get_abstract(bibcode),
        get_arxiv_html(client, arxiv_html),
    )

    arxiv_id = arxiv_html.split("/")[-1]
    arxiv_figures = parse_arxiv_html(arxiv_html_content, arxiv_id)

    data_file_figures: list[Figure] = []
    for f in arxiv_figures:
        data_file_figures.append(
            Figure(id=f.id, figure_content=f.content, caption=f.caption)
        )

    return DataFile(abstract=abstract, figures=data_file_figures)


async def main():
    async with httpx2.AsyncClient() as client:
        ads_client = AdsClient(client, ADS_API_KEY)

        async def publication_coroutine(publication: Publication):
            bibcode = publication.bibcode
            logger.info(f"bibcode={bibcode}...start")

            try:
                data_file = None
                if publication.arxiv_html:
                    logger.debug(f"getting figures from arxiv html...")
                    data_file = await data_file_from_arxiv(
                        ads_client, client, bibcode, publication.arxiv_html
                    )
                else:
                    if not publication.published():
                        logger.debug(
                            f"bibcode={bibcode} not published and no arxiv html"
                        )
                    else:
                        logger.debug(f"bibcode={bibcode} making datafile")
                        data_file = await data_file_from_ads(
                            ads_client, client, publication.bibcode
                        )

                if data_file is not None:
                    write_data_file(publication, data_file)
                else:
                    logger.debug(f"bibcode={bibcode} no datafile to write")
            except Exception as e:
                logger.exception(e)

            logger.info(f"bibcode={bibcode}...done")

        publication_coroutines = []
        for publication in get_publications():
            publication_coroutines.append(publication_coroutine(publication))

        t1 = time.perf_counter()
        logger.debug(f"main ...start")
        await asyncio.gather(*publication_coroutines)
        elasped_s = time.perf_counter() - t1
        logger.debug(f"main ...done elapsed={elasped_s:.2f}")

if __name__ == "__main__":
    asyncio.run(main())
