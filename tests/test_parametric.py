"""Veri odaklı (parametrik) testler; veriler data/test_data.json içinden gelir."""
import json
from pathlib import Path

import pytest

from framework import schemas
from framework.validators import assert_schema, assert_status

pytestmark = pytest.mark.parametric

DATA = json.loads((Path(__file__).parent.parent / "data" / "test_data.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", DATA["new_posts"], ids=[c["id"] for c in DATA["new_posts"]])
def test_create_post_with_various_payloads(api, case):
    r = api.post("/posts", json=case["payload"])
    assert_status(r, 201)
    body = r.json()
    assert_schema(body, schemas.POST)
    for k, v in case["payload"].items():
        assert body[k] == v


@pytest.mark.parametrize("user_id", DATA["user_ids"])
def test_each_user_exists_and_owns_ten_posts(api, user_id):
    u = api.get(f"/users/{user_id}")
    assert_status(u, 200)
    assert_schema(u.json(), schemas.USER)
    posts = api.get("/posts", params={"userId": user_id}).json()
    assert len(posts) == 10 and all(p["userId"] == user_id for p in posts)


@pytest.mark.parametrize("post_id", DATA["post_ids_for_comments"])
def test_comments_belong_to_requested_post(api, post_id):
    r = api.get(f"/posts/{post_id}/comments")
    assert_status(r, 200)
    body = r.json()
    assert_schema(body, schemas.list_of(schemas.COMMENT))
    assert body and all(c["postId"] == post_id for c in body)
