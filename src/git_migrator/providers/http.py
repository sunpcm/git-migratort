from collections.abc import Iterator
from urllib.parse import urljoin

import requests


class RestClient:
    def __init__(self, base_url: str, token: str, token_header: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.session = requests.Session()
        self.session.headers.update({token_header: token})

    def url(self, path: str) -> str:
        return urljoin(self.base_url, path.lstrip("/"))

    def get(self, path: str, **kwargs: object) -> requests.Response:
        response = self.session.get(self.url(path), **kwargs)
        response.raise_for_status()
        return response

    def post(self, path: str, **kwargs: object) -> requests.Response:
        response = self.session.post(self.url(path), **kwargs)
        response.raise_for_status()
        return response

    def paginated_get(self, path: str, params: dict[str, object] | None = None) -> Iterator[dict[str, object]]:
        page = 1
        params = dict(params or {})
        while True:
            response = self.get(path, params={**params, "page": page})
            payload = response.json()
            if not payload:
                break
            if not isinstance(payload, list):
                raise TypeError(f"Expected list response from {path}, got {type(payload)!r}")
            for item in payload:
                yield item
            next_page = response.headers.get("X-Next-Page")
            if next_page:
                page = int(next_page)
                continue
            page += 1

