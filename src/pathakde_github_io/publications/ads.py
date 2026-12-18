import requests
from loguru import logger

from pathakde_github_io.publications.figures import GraphicsRes


class AdsClient:
    authorization: str

    def __init__(self, api_key: str):
        self.authorization = f"Bearer {api_key}"

    def get_graphics(self, bibcode: str, api_key: str) -> list[GraphicsRes]:
        res = requests.get(
            f"https://api.adsabs.harvard.edu/v1/graphics/{bibcode}",
            headers={
                "accept": "application/json",
                "authorization": f"Bearer {api_key}",
            },
        )

        if res.ok:
            body = res.json()
            return GraphicsRes(**body)
        else:
            return res.text
