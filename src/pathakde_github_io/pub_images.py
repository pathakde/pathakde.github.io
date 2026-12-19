import os

from dotenv import find_dotenv, load_dotenv
from loguru import logger

from pathakde_github_io.publications.ads import AdsClient
from pathakde_github_io.site.site import (
    get_publications,
    write_data_file,
    DataFile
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


def main():
    for publication in get_publications():
        if not publication.published():
            logger.debug(f"bibcode={bibcode} not published")
        else:
            try:
                bibcode = publication.bibcode

                logger.debug("========")
                logger.debug(
                    f"publication found bibcode={bibcode} downloaded={publication.has_downloaded_images()}"
                )

                abstract = ads_client.get_abstract(bibcode)
                logger.info(f"loaded abstract={abstract}")

                graphics = ads_client.get_graphics(bibcode)
                logger.info(f"loaded graphics={graphics}")

                for f in graphics.figures:
                    for i in f.images:
                        logger.info(f"image_link={i.highres_image_link()}")
                
                data_file = DataFile(abstract, [])

                write_data_file(publication, data_file)
            except Exception as e:
                logger.exception(e)


if __name__ == "__main__":
    main()
