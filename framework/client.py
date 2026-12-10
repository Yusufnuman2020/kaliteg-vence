"""requests tabanlı, istek kaydı tutan API istemcisi."""
import logging
import re
from dataclasses import dataclass, field

import requests

log = logging.getLogger("api")


def normalize_endpoint(path: str) -> str:
    """'/posts/5/comments?x=1' -> '/posts/{id}/comments' (kapsam hesabı için)."""
    path = path.split("?", 1)[0]
    return re.sub(r"/\d+(?=/|$)", "/{id}", path)


@dataclass
class CoverageRecorder:
    """Çağrılan (metot, uç nokta) ikililerini ve istek süresini toplar."""
    hits: set = field(default_factory=set)
    total_requests: int = 0
    total_time: float = 0.0

    def record(self, method, path, elapsed):
        self.hits.add((method.upper(), normalize_endpoint(path)))
        self.total_requests += 1
        self.total_time += elapsed


class ApiClient:
    def __init__(self, base_url, timeout=10, recorder=None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.recorder = recorder
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def request(self, method, path, **kwargs):
        kwargs.setdefault("timeout", self.timeout)
        resp = self.session.request(method, self.base_url + path, **kwargs)
        elapsed = resp.elapsed.total_seconds()
        log.info("%s %s -> %s (%.3fs)", method, path, resp.status_code, elapsed)
        if self.recorder:
            self.recorder.record(method, path, elapsed)
        return resp

    def get(self, path, **kw):
        return self.request("GET", path, **kw)

    def post(self, path, json=None, **kw):
        return self.request("POST", path, json=json, **kw)

    def put(self, path, json=None, **kw):
        return self.request("PUT", path, json=json, **kw)

    def patch(self, path, json=None, **kw):
        return self.request("PATCH", path, json=json, **kw)

    def delete(self, path, **kw):
        return self.request("DELETE", path, **kw)
