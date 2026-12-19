import httpx2
from loguru import logger

from pathakde_github_io.publications.model import AbstractRes, GraphicsRes
from pathakde_github_io.time_helper import to_ms


class AdsClient:
    authorization: str
    client: httpx2.AsyncClient

    def __init__(self, client: httpx2.AsyncClient, api_key: str):
        self.authorization = f"Bearer {api_key}"
        self.client = client

    async def get_graphics(self, bibcode: str):
        res = await self.client.get(
            f"https://api.adsabs.harvard.edu/v1/graphics/{bibcode}",
            headers={
                "accept": "application/json",
                "authorization": self.authorization,
            },
        )

        logger.debug(f"bibcode={bibcode} get_graphics elapsed={to_ms(res.elapsed)}ms")

        if res.is_success:
            body = res.json()
            return GraphicsRes(**body)
        else:
            raise Exception(
                f"bibcode={bibcode} did not get ok response for get_graphics status={res.status_code} text={res.text}"
            )

    async def get_abstract(self, bibcode: str):
        res = await self.client.get(
            f"https://api.adsabs.harvard.edu/v1/search/query?q=bibcode%3A{bibcode}&fl=abstract",
            headers={"accept": "application/json", "authorization": self.authorization},
        )

        logger.debug(f"bibcode={bibcode} get_abstract elapsed={to_ms(res.elapsed)}ms")

        if res.is_success:
            body = res.json()
            abstract_res = AbstractRes(**body)
            docs = abstract_res.response.docs
            if len(docs) == 0:
                logger.warning(f"bibcode={bibcode} no docs for [get_abstract]={body}")
                return None

            if len(docs) > 1:
                logger.warning(f"bibcode={bibcode} multiple docs for [get_abstract]={body}")

            return docs[0].abstract
        else:
            raise Exception(
                f"bibcode={bibcode} did not get ok response for get_abstract status={res.status_code} text={res.text}"
            )
