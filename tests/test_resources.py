"""users, comments, todos ve ilişkili (nested) kaynaklar."""
import pytest

from framework import schemas
from framework.validators import assert_schema, assert_status

pytestmark = pytest.mark.schema


def test_list_users_schema(api):
    r = api.get("/users")
    assert_status(r, 200)
    body = r.json()
    assert len(body) == 10
    assert_schema(body, schemas.list_of(schemas.USER))


def test_get_user_schema(api):
    r = api.get("/users/1")
    assert_status(r, 200)
    assert_schema(r.json(), schemas.USER)


def test_nested_post_comments(api):
    r = api.get("/posts/1/comments")
    assert_status(r, 200)
    body = r.json()
    assert len(body) == 5
    assert_schema(body, schemas.list_of(schemas.COMMENT))
    assert all(c["postId"] == 1 for c in body)


def test_comments_filter_by_post_id(api):
    r = api.get("/comments", params={"postId": 3})
    assert_status(r, 200)
    body = r.json()
    assert body and all(c["postId"] == 3 for c in body)


def test_list_todos_schema(api):
    r = api.get("/todos")
    assert_status(r, 200)
    body = r.json()
    assert len(body) == 200
    assert_schema(body, schemas.list_of(schemas.TODO))


def test_posts_filter_by_user_id_returns_only_that_user(api):
    r = api.get("/posts", params={"userId": 1})
    assert_status(r, 200)
    body = r.json()
    assert len(body) == 10
    assert all(p["userId"] == 1 for p in body)
