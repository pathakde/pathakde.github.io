import re

import nh3
import requests
from bs4 import BeautifulSoup
from loguru import logger

from pathakde_github_io.publications.model import AstroExplorerImage


def get_caption(image: AstroExplorerImage) -> str:
    url = image.highres

    def get_html(url: str) -> str:
        response = requests.get(url)

        if response.status_code == 200:
            return response.text
        else:
            logger.error(
                "Failed to fetch page. status={status} | text={text}",
                status=response.status_code,
                text=response.text,
            )

    def strip_outer_div_or_p(html_string: str):
        # Matches a starting <div or <p tag, capturing the tag name,
        # allows attributes inside the tag, and ensures it ends with the matching closure.
        pattern = r"^<(div|p)(?:\s+[^>]*)?>(.*)</\1>$"

        cleaned_string = html_string.strip()
        while True:
            cleaned_string = cleaned_string.strip()
            match = re.match(pattern, cleaned_string, re.DOTALL)

            if match:
                cleaned_string = match.group(2)
            else:
                return cleaned_string

    def parse_caption(html_string):
        soup = BeautifulSoup(html_string, "html.parser")
        image_figures = soup.find_all(id="image-figure")
        image_captions = soup.find_all(id="image-caption")

        # TODO: if more than one of either log error do nothing

        # parse figure number
        match = (
            re.search(r"Figure \d+\.?", image_figures[0].get_text())
            if image_figures
            else ""
        )
        figure_number = match.group() if match else ""

        # parse caption content
        cleaned_caption_content = (
            nh3.clean(
                str(image_captions[0]),
                url_relative=("rewrite_with_base", "http://www.astroexplorer.org"),
            )
            if image_captions
            else ""
        )
        cleaned_caption_content = strip_outer_div_or_p(cleaned_caption_content)
        if figure_number:
            return f"<strong>{figure_number}</strong> {cleaned_caption_content}"
        return cleaned_caption_content

    return parse_caption(get_html(url))
