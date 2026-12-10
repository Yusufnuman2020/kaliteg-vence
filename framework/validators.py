"""Yeniden kullanılabilir doğrulama (assertion) yardımcıları."""
import jsonschema


def assert_status(resp, expected):
    expected = expected if isinstance(expected, (list, tuple, set)) else [expected]
    assert resp.status_code in expected, (
        f"Beklenen durum kodu {sorted(expected)}, gelen {resp.status_code} "
        f"({resp.request.method} {resp.url})"
    )


def assert_json_content_type(resp):
    ctype = resp.headers.get("Content-Type", "")
    assert "application/json" in ctype, f"Content-Type JSON değil: {ctype!r}"


def assert_schema(data, schema):
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as e:
        path = "/".join(str(p) for p in e.absolute_path) or "<kök>"
        raise AssertionError(f"Şema hatası @ {path}: {e.message}") from None


def assert_response_time(resp, max_seconds):
    t = resp.elapsed.total_seconds()
    assert t <= max_seconds, f"Yanıt süresi {t:.3f}s > eşik {max_seconds}s"
