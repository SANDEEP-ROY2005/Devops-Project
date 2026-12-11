"""Lightweight performance test verifying API responsiveness under concurrent load."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests
from werkzeug.serving import make_server

from app import create_app

pytestmark = pytest.mark.performance


def test_concurrent_api_requests_performance(tmp_path):
    """Send 50 concurrent read/write requests and verify success rate and latency."""
    flask_app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "perf.db"),
        }
    )
    server = make_server("127.0.0.1", 0, flask_app, threaded=True)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{port}"

    def worker(index: int) -> float:
        t0 = time.perf_counter()
        create_res = requests.post(
            f"{base_url}/api/tasks",
            json={"title": f"Perf Task {index}", "priority": "medium"},
            timeout=5,
        )
        assert create_res.status_code == 201
        list_res = requests.get(f"{base_url}/api/tasks", timeout=5)
        assert list_res.status_code == 200
        return time.perf_counter() - t0

    try:
        start_all = time.perf_counter()
        with ThreadPoolExecutor(max_workers=10) as pool:
            latencies = list(pool.map(worker, range(25)))
        total_elapsed = time.perf_counter() - start_all

        assert len(latencies) == 25
        assert max(latencies) < 3.0
        assert total_elapsed < 10.0
    finally:
        server.shutdown()
        thread.join(timeout=5)
