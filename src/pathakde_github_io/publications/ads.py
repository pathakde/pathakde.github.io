import requests
from loguru import logger

from pathakde_github_io.publications.model import AbstractRes, GraphicsRes


class AdsClient:
    authorization: str

    def __init__(self, api_key: str):
        self.authorization = f"Bearer {api_key}"

    def get_graphics(self, bibcode: str):
        res = requests.get(
            f"https://api.adsabs.harvard.edu/v1/graphics/{bibcode}",
            headers={
                "accept": "application/json",
                "authorization": self.authorization,
            },
        )

        if res.ok:
            body = res.json()
            return GraphicsRes(**body)
        else:
            raise Exception(
                f"did not get ok response for get_graphics status={res.status_code} text={res.text}"
            )

    def get_abstract(self, bibcode: str):
        res = requests.get(
            f"https://api.adsabs.harvard.edu/v1/search/query?q=bibcode%3A{bibcode}&fl=abstract",
            headers={"accept": "application/json", "authorization": self.authorization},
        )

        if res.ok:
            body = res.json()
            abstract_res = AbstractRes(**body)
            docs = abstract_res.response.docs
            if len(docs) == 0:
                logger.warning(f"no docs for [get_abstract]={body}")
                return None

            if len(docs) > 1:
                logger.warning(f"multiple docs for [get_abstract]={body}")

            return docs[0].abstract
        else:
            raise Exception(
                f"did not get ok response for get_abstract status={res.status_code} text={res.text}"
            )
