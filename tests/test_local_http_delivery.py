"""Smoke-test the repository's static app delivery over local HTTP.

Run with:
    python -m unittest discover -s tests -p test_local_http_delivery.py -v

This verifies static HTTP delivery only. It does not replace browser-level testing
of iframe handshakes, media playback, or interactive behaviour.
"""

from __future__ import annotations

import json
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class QuietStaticHandler(SimpleHTTPRequestHandler):
    """Serve the repository without noisy per-request console output."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPOSITORY_ROOT), **kwargs)

    def log_message(self, format, *args):
        pass


class LocalHttpDeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietStaticHandler)
        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever,
            name="dj-local-http-smoke-test",
            daemon=True,
        )
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=5)

    def fetch(self, path: str, method: str = "GET"):
        request = Request(f"{self.base_url}/{quote(path, safe='/')}", method=method)
        try:
            return urlopen(request, timeout=10)
        except HTTPError as error:
            self.fail(f"HTTP {error.code} for /{path}")

    def test_root_entrypoint_is_served_and_targets_room(self):
        with self.fetch("") as response:
            self.assertEqual(response.status, 200)
            html = response.read().decode("utf-8")
        self.assertIn('url=pages/room.html', html)
        self.assertIn('window.location.replace("pages/room.html")', html)

    def test_runtime_pages_are_served(self):
        for path in (
            "pages/room.html",
            "pages/music-player.html",
            "pages/ufo-catcher.html",
            "pages/dress-up.html",
        ):
            with self.subTest(path=path), self.fetch(path) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("text/html", response.headers.get("Content-Type", ""))
                self.assertTrue(response.read(), f"Empty response body for /{path}")

    def test_all_repository_json_files_are_served_and_parse(self):
        paths = sorted((REPOSITORY_ROOT / "data").rglob("*.json"))
        self.assertTrue(paths, "No repository JSON files were found")
        for local_path in paths:
            relative_path = local_path.relative_to(REPOSITORY_ROOT).as_posix()
            with self.subTest(path=relative_path), self.fetch(relative_path) as response:
                self.assertEqual(response.status, 200)
                payload = json.loads(response.read().decode("utf-8"))
                self.assertIsNotNone(payload)

    def test_bundled_audio_files_are_reachable(self):
        paths = sorted((REPOSITORY_ROOT / "assets" / "audio").rglob("*.m4a"))
        self.assertTrue(paths, "No bundled M4A audio files were found")
        for local_path in paths:
            relative_path = local_path.relative_to(REPOSITORY_ROOT).as_posix()
            with self.subTest(path=relative_path), self.fetch(relative_path, method="HEAD") as response:
                self.assertEqual(response.status, 200)
                self.assertGreater(int(response.headers.get("Content-Length", "0")), 0)


if __name__ == "__main__":
    unittest.main()
