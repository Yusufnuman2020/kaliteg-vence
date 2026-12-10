"""JSONPlaceholder davranışını taklit eden yerel sahte (mock) sunucu.

Yalnızca standart kütüphane kullanır. Yazma işlemleri (POST/PUT/PATCH/DELETE),
JSONPlaceholder'daki gibi kalıcı değildir: yanıt döner, veri değişmez.

MOCK_FAULT ortam değişkeni ile bilinçli hata enjekte edilebilir
(framework'ün hata yakalama yeteneğini ölçmek için):
  post_status_200, missing_title, userid_string, filter_ignored,
  slow_posts, delete_404, wrong_count
"""
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FAULTS = {"post_status_200", "missing_title", "userid_string", "filter_ignored",
          "slow_posts", "delete_404", "wrong_count"}


def _build_data():
    users = [{
        "id": i, "name": f"User {i}", "username": f"user{i}",
        "email": f"user{i}@example.com",
        "address": {"street": f"Street {i}", "suite": f"Apt. {i}", "city": "Ankara",
                    "zipcode": f"06{i:03d}", "geo": {"lat": "39.93", "lng": "32.85"}},
        "phone": f"555-000{i}", "website": f"user{i}.example.com",
        "company": {"name": f"Company {i}", "catchPhrase": "Quality first", "bs": "test bs"},
    } for i in range(1, 11)]
    posts = [{"userId": (i - 1) // 10 + 1, "id": i, "title": f"Post title {i}",
              "body": f"Post body {i}"} for i in range(1, 101)]
    comments = [{"postId": (i - 1) // 5 + 1, "id": i, "name": f"Comment {i}",
                 "email": f"commenter{i}@example.com", "body": f"Comment body {i}"}
                for i in range(1, 501)]
    todos = [{"userId": (i - 1) // 20 + 1, "id": i, "title": f"Todo {i}",
              "completed": i % 2 == 0} for i in range(1, 201)]
    return {"users": users, "posts": posts, "comments": comments, "todos": todos}


def make_handler(fault=None):
    data = _build_data()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):  # sessiz
            pass

        def handle_one_request(self):
            # Handler örneği keep-alive boyunca yaşar; istek başına önbelleği sıfırla.
            self.__dict__.pop("_cached_body", None)
            super().handle_one_request()

        # -- yardımcılar --
        def _send(self, status, payload):
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self):
            # Gövde her zaman tüketilmeli; aksi halde keep-alive bağlantısı bozulur.
            if not hasattr(self, "_cached_body"):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                try:
                    self._cached_body = json.loads(raw) if raw else {}
                except ValueError:
                    self._cached_body = {}
            return self._cached_body

        def _route(self):
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            m = re.fullmatch(r"/(posts|comments|users|todos)(?:/(\d+))?(?:/(comments))?", u.path)
            return m, q

        def _apply_faults_item(self, res, item):
            item = dict(item)
            if res == "posts" and fault == "missing_title":
                item.pop("title", None)
            if res == "posts" and fault == "userid_string":
                item["userId"] = str(item["userId"])
            return item

        # -- metotlar --
        def do_GET(self):
            m, q = self._route()
            if not m:
                return self._send(404, {})
            res, rid, sub = m.groups()
            coll = data[res]
            if rid is None:
                if res == "posts" and fault == "slow_posts":
                    time.sleep(2.3)
                items = coll
                if fault != "filter_ignored":
                    for k, v in q.items():
                        items = [x for x in items if str(x.get(k)) == v]
                if res == "posts" and fault == "wrong_count" and not q:
                    items = items[:-1]
                return self._send(200, [self._apply_faults_item(res, x) for x in items])
            item = next((x for x in coll if x["id"] == int(rid)), None)
            if item is None:
                return self._send(404, {})
            if sub == "comments":
                if res != "posts":
                    return self._send(404, {})
                return self._send(200, [c for c in data["comments"] if c["postId"] == item["id"]])
            return self._send(200, self._apply_faults_item(res, item))

        def do_POST(self):
            self._body()
            m, _ = self._route()
            if not m or m.group(2) or m.group(3):
                return self._send(404, {})
            res = m.group(1)
            new = {**self._body(), "id": len(data[res]) + 1}
            self._send(200 if (res == "posts" and fault == "post_status_200") else 201, new)

        def _update(self, merge):
            self._body()
            m, _ = self._route()
            if not m or not m.group(2) or m.group(3):
                return self._send(404, {})
            res, rid = m.group(1), int(m.group(2))
            item = next((x for x in data[res] if x["id"] == rid), None)
            if item is None:
                return self._send(404, {})
            body = self._body()
            out = {**item, **body, "id": rid} if merge else {**body, "id": rid}
            self._send(200, out)

        def do_PUT(self):
            self._update(merge=False)

        def do_PATCH(self):
            self._update(merge=True)

        def do_DELETE(self):
            self._body()
            m, _ = self._route()
            if not m or not m.group(2) or m.group(3):
                return self._send(404, {})
            if fault == "delete_404" and m.group(1) == "posts":
                return self._send(404, {})
            self._send(200, {})

    return Handler


class MockServer:
    def __init__(self, port=0, fault=None):
        if fault and fault not in FAULTS:
            raise ValueError(f"Bilinmeyen hata modu: {fault}")
        self.httpd = ThreadingHTTPServer(("127.0.0.1", port), make_handler(fault))
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def url(self):
        return f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def start(self):
        self.thread.start()
        return self

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()


if __name__ == "__main__":
    import os
    s = MockServer(port=int(os.getenv("PORT", "8000")), fault=os.getenv("MOCK_FAULT") or None).start()
    print("Mock sunucu:", s.url)
    s.thread.join()
