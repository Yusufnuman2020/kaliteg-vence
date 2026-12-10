"""Yanıt süresi doğrulamaları (eşik: framework/config.py -> MAX_RESPONSE_TIME)."""
import pytest

from framework import config
from framework.validators import assert_response_time, assert_status

pytestmark = pytest.mark.performance


@pytest.mark.parametrize("path", ["/posts", "/posts/1", "/users", "/comments", "/todos"])
def test_get_response_time_within_threshold(api, path):
    r = api.get(path)
    assert_status(r, 200)
    assert_response_time(r, config.MAX_RESPONSE_TIME)


def test_create_post_response_time(api):
    r = api.post("/posts", json={"userId": 1, "title": "t", "body": "b"})
    assert_status(r, 201)
    assert_response_time(r, config.MAX_RESPONSE_TIME)
