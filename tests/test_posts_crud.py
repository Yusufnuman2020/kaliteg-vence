"""/posts kaynağı için CRUD, şema ve içerik testleri."""
import pytest

from framework import schemas
from framework.validators import assert_json_content_type, assert_schema, assert_status

pytestmark = pytest.mark.crud


def test_list_posts(api):
    r = api.get("/posts")
    assert_status(r, 200)
    assert_json_content_type(r)
    body = r.json()
    assert len(body) == 100
    assert_schema(body, schemas.list_of(schemas.POST))


def test_get_single_post(api):
    r = api.get("/posts/1")
    assert_status(r, 200)
    body = r.json()
    assert_schema(body, schemas.POST)
    assert body["id"] == 1


def test_create_post_returns_201_and_echo(api):
    payload = {"userId": 1, "title": "foo", "body": "bar"}
    r = api.post("/posts", json=payload)
    assert_status(r, 201)
    body = r.json()
    assert_schema(body, schemas.POST)
    assert {k: body[k] for k in payload} == payload
    assert body["id"] == 101


def test_put_replaces_post(api):
    payload = {"userId": 1, "title": "yeni baslik", "body": "yeni govde"}
    r = api.put("/posts/1", json=payload)
    assert_status(r, 200)
    body = r.json()
    assert_schema(body, schemas.POST)
    assert body["id"] == 1 and body["title"] == "yeni baslik"


def test_patch_updates_only_given_field(api):
    original = api.get("/posts/2").json()
    r = api.patch("/posts/2", json={"title": "sadece baslik"})
    assert_status(r, 200)
    body = r.json()
    assert body["title"] == "sadece baslik"
    assert body["body"] == original["body"]      # diğer alanlar korunmalı
    assert body["userId"] == original["userId"]


def test_delete_post(api):
    r = api.delete("/posts/1")
    assert_status(r, 200)
    assert r.json() == {}
