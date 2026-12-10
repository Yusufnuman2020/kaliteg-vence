"""Ortak fixture'lar, kapsam raporu ve oturum özeti."""
import json
import os
import time
from pathlib import Path

import pytest

from framework import config
from framework.client import ApiClient, CoverageRecorder

ROOT = Path(__file__).parent
REPORTS = ROOT / "reports"
RECORDER = CoverageRecorder()
_T0 = time.time()


@pytest.fixture(scope="session")
def base_url():
    """API_BASE_URL verilmişse onu, yoksa yerel sahte sunucuyu kullanır."""
    if config.API_BASE_URL:
        yield config.API_BASE_URL
        return
    from mock_server.server import MockServer
    server = MockServer(fault=os.getenv("MOCK_FAULT") or None).start()
    yield server.url
    server.stop()


@pytest.fixture(scope="session")
def api(base_url):
    return ApiClient(base_url, timeout=config.REQUEST_TIMEOUT, recorder=RECORDER)


@pytest.fixture(scope="session")
def test_data():
    with open(ROOT / "data" / "test_data.json", encoding="utf-8") as f:
        return json.load(f)


def pytest_sessionfinish(session, exitstatus):
    """Uç nokta kapsamı ve çalışma süresi özetini reports/ altına yazar."""
    catalog = set(config.ENDPOINT_CATALOG)
    covered = catalog & RECORDER.hits
    tr = session.config.pluginmanager.get_plugin("terminalreporter")
    stats = tr.stats if tr else {}
    count = lambda k: len(stats.get(k, []))
    summary = {
        "toplam_uc_nokta": len(catalog),
        "kapsanan_uc_nokta": len(covered),
        "uc_nokta_kapsami_yuzde": round(100 * len(covered) / len(catalog), 1),
        "kapsanmayan": sorted(f"{m} {p}" for m, p in catalog - covered),
        "toplam_http_istegi": RECORDER.total_requests,
        "ortalama_yanit_suresi_sn": round(RECORDER.total_time / max(RECORDER.total_requests, 1), 4),
        "gecen": count("passed"), "basarisiz": count("failed"), "atlanan": count("skipped"),
        "toplam_calisma_suresi_sn": round(time.time() - _T0, 2),
    }
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
