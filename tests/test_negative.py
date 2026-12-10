"""Olumsuz (negatif) senaryolar: var olmayan kaynak, geçersiz yol/metot."""
import json
from pathlib import Path

import pytest

from framework.validators import assert_status

pytestmark = pytest.mark.negative

MISSING_IDS = json.loads(
    (Path(__file__).parent.parent / "data" / "test_data.json").read_text(encoding="utf-8")
)["missing_ids"]


@pytest.mark.parametrize("missing_id", MISSING_IDS)
def test_get_nonexistent_post_returns_404(api, missing_id):
    assert_status(api.get(f"/posts/{missing_id}"), 404)


@pytest.mark.parametrize("path", ["/postz", "/posts/abc", "/unknown/1", "/posts/1/unknown"])
def test_invalid_paths_return_404(api, path):
    assert_status(api.get(path), 404)


def test_nonexistent_user_returns_404(api):
    assert_status(api.get("/users/9999"), 404)


def test_delete_on_collection_is_not_allowed(api):
    assert_status(api.delete("/posts"), [404, 405])


def test_post_on_item_is_not_allowed(api):
    assert_status(api.post("/posts/1", json={"title": "x"}), [404, 405])


def test_filter_with_no_match_returns_empty_list(api):
    r = api.get("/posts", params={"userId": 9999})
    assert_status(r, 200)
    assert r.json() == []
