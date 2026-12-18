import os

from dotenv import find_dotenv, load_dotenv
from loguru import logger

from pathakde_github_io.site.site import (
    get_publications,
)

if not find_dotenv():
    logger.error(".env file is missing :(")
    raise Exception("missing .env file")
load_dotenv()

ADS_API_KEY = os.environ["ADS_API_KEY"]
if not ADS_API_KEY.strip():
    raise Exception("ADS_API_KEY is not set")

DOWNLOAD_FIGURES = os.environ.get("DOWNLOAD_FIGURES").lower() == "true"


def main():
    for publication in get_publications():
        bibcode = publication.bibcode

        logger.debug("========")
        logger.debug(f"publication={publication} bibcode={bibcode}")


if __name__ == "__main__":
    main()
