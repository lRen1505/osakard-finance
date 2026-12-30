"""Measure the seven-card demo over loopback; never accept an external target."""
import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from threading import Barrier, Thread
from unittest.mock import patch
from urllib.request import ProxyHandler, Request, build_opener

import uvicorn

from frontend.demo_api import main as demo


def measure(app, **_):
    clients = 20
    barrier = Barrier(clients, timeout=30)
    profile = json.dumps(dict(income_min="1000", income_max="2000", payment_mode="full",
                              currency="PEN", monthly_spending=[{"amount": "500"}])).encode()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="warning"))
        thread = Thread(target=server.run, kwargs={"sockets": [listener]})
        thread.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started:
                if not thread.is_alive() or time.monotonic() >= deadline:
                    raise RuntimeError("Demo startup failed")
                time.sleep(0.05)

            def journey(_):
                http = build_opener(ProxyHandler({}))
                results = []
                for path, body, key in (("catalog/cards", None, "items"),
                                        ("recommendations", profile, "alternatives")):
                    barrier.wait()
                    start = time.perf_counter()
                    request = Request(f"http://127.0.0.1:{port}/api/v1/{path}", data=body,
                                      headers={"Content-Type": "application/json"} if body else {})
                    with http.open(request, timeout=30) as r:
                        assert r.status == 200 and json.load(r)[key]
                    results.append(time.perf_counter() - start)
                return results

            with ThreadPoolExecutor(clients) as pool:
                samples = list(pool.map(journey, range(clients)))
            for name, durations in zip(("catalog", "recommendations"), zip(*samples)):
                ordered = sorted(durations)
                print(f"{name}: {clients} responses, p95={ordered[ceil(.95 * clients)-1]:.3f}s, "
                      f"max={ordered[-1]:.3f}s")
        finally:
            server.should_exit = True
            thread.join()


if __name__ == "__main__":
    with patch("frontend.demo_api.uvicorn.run", measure):
        demo()
