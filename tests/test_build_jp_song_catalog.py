from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build-jp-song-catalog.py"
SPEC = importlib.util.spec_from_file_location("build_jp_song_catalog", SCRIPT)
CATALOG = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(CATALOG)


class CatalogueBuildTests(unittest.TestCase):
    def build_in_temp_directory(self, source_data):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        playlist_dir = root / "data" / "playlists"
        playlist_dir.mkdir(parents=True)
        output = playlist_dir / "jp-song-catalog.json"
        for filename, data in source_data.items():
            (playlist_dir / filename).write_text(
                json.dumps(data), encoding="utf-8"
            )
        return temporary, root, playlist_dir, output

    def test_build_deduplicates_in_natural_file_order(self):
        temporary, root, playlist_dir, output = self.build_in_temp_directory({
            "wsilt10.json": {
                "entries": [{"id": "c1D2e3F4g5H", "title": "Tenth"}]
            },
            "wsilt2.json": {
                "entries": [
                    {"id": "a1B2c3D4e5F", "title": "First copy"},
                    {"url": "https://youtu.be/b1C2d3E4f5G", "title": "Second"},
                ]
            },
            "wsilt1.json": {
                "entries": [
                    {"id": "a1B2c3D4e5F", "title": "Original copy"},
                    {"id": "invalid", "title": "Rejected"},
                ]
            },
        })
        try:
            with patch.object(CATALOG, "ROOT", root), \
                 patch.object(CATALOG, "PLAYLIST_DIR", playlist_dir), \
                 patch.object(CATALOG, "OUTPUT", output), \
                 redirect_stdout(StringIO()):
                CATALOG.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(
                result["sources"],
                ["wsilt1.json", "wsilt2.json", "wsilt10.json"],
            )
            self.assertEqual(result["uniqueSongCount"], 3)
            self.assertEqual(
                result["songs"][0]["title"],
                "Original copy",
            )
            self.assertEqual(result["songs"][1]["videoId"], "b1C2d3E4f5G")
            self.assertNotIn("uploadDate", result["songs"][0])
        finally:
            temporary.cleanup()

    def test_empty_or_invalid_sources_do_not_replace_existing_catalogue(self):
        temporary, root, playlist_dir, output = self.build_in_temp_directory({
            "wsilt1.json": {"entries": [{"id": "not-a-video-id"}]}
        })
        try:
            output.write_text("keep existing catalogue", encoding="utf-8")
            with patch.object(CATALOG, "ROOT", root), \
                 patch.object(CATALOG, "PLAYLIST_DIR", playlist_dir), \
                 patch.object(CATALOG, "OUTPUT", output), \
                 redirect_stdout(StringIO()):
                with self.assertRaises(SystemExit):
                    CATALOG.main()
            self.assertEqual(
                output.read_text(encoding="utf-8"),
                "keep existing catalogue",
            )
        finally:
            temporary.cleanup()


    def test_preserves_old_dates_but_prefers_fresh_source_dates(self):
        kept_id = "a1B2c3D4e5F"
        refreshed_id = "b1C2d3E4f5G"
        temporary, root, playlist_dir, output = self.build_in_temp_directory({
            "wsilt1.json": {
                "entries": [
                    {"id": kept_id, "title": "Kept date", "timestamp": 0},
                    {
                        "id": refreshed_id,
                        "title": "Fresh date",
                        "upload_date": "20261129",
                    },
                ]
            }
        })
        try:
            output.write_text(json.dumps({
                "songs": [
                    {"videoId": kept_id, "uploadDate": "20100102"},
                    {"videoId": refreshed_id, "uploadDate": "19990101"},
                ]
            }), encoding="utf-8")
            with patch.object(CATALOG, "ROOT", root), \
                 patch.object(CATALOG, "PLAYLIST_DIR", playlist_dir), \
                 patch.object(CATALOG, "OUTPUT", output), \
                 redirect_stdout(StringIO()):
                CATALOG.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            dates = {song["videoId"]: song["uploadDate"] for song in result["songs"]}
            self.assertEqual(dates[kept_id], "20100102")
            self.assertEqual(dates[refreshed_id], "20261129")
        finally:
            temporary.cleanup()


class VideoIdTests(unittest.TestCase):
    def test_accepts_raw_video_id(self):
        self.assertEqual(CATALOG.video_id({"id": "a1B2c3D4e5F"}), "a1B2c3D4e5F")

    def test_accepts_supported_youtube_urls(self):
        cases = [
            "https://youtu.be/a1B2c3D4e5F",
            "https://www.youtube.com/watch?v=a1B2c3D4e5F",
            "https://m.youtube.com/watch?v=a1B2c3D4e5F",
            "https://youtube.com/embed/a1B2c3D4e5F",
            "https://youtube.com/shorts/a1B2c3D4e5F",
            "https://youtube.com/live/a1B2c3D4e5F",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(CATALOG.video_id({"url": url}), "a1B2c3D4e5F")

    def test_rejects_untrusted_hosts_and_invalid_ids(self):
        cases = [
            "https://notyoutube.com/watch?v=a1B2c3D4e5F",
            "https://youtube.com.evil.test/watch?v=a1B2c3D4e5F",
            "https://youtu.be/too-short",
            "ftp://youtube.com/watch?v=a1B2c3D4e5F",
            "javascript:alert(1)",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(CATALOG.video_id({"url": url}), "")

    def test_invalid_direct_id_falls_back_to_valid_url(self):
        self.assertEqual(
            CATALOG.video_id({
                "id": "invalid",
                "url": "https://youtu.be/a1B2c3D4e5F",
            }),
            "a1B2c3D4e5F",
        )


class MetadataTests(unittest.TestCase):
    def test_upload_date_prefers_explicit_metadata(self):
        self.assertEqual(
            CATALOG.upload_date({
                "upload_date": "20261130",
                "timestamp": 0,
            }),
            "20261130",
        )

    def test_zero_timestamp_is_treated_as_missing_youtube_metadata(self):
        self.assertEqual(CATALOG.upload_date({"timestamp": 0}), "")

    def test_invalid_timestamp_is_ignored(self):
        self.assertEqual(CATALOG.upload_date({"timestamp": "not-a-date"}), "")

    def test_thumbnail_width_handles_bad_metadata(self):
        entry = {
            "thumbnails": [
                {"url": "https://img.example/small.jpg", "width": "bad"},
                {"url": "https://img.example/large.jpg", "width": 480},
                {"url": "https://img.example/unknown.jpg"},
            ]
        }
        self.assertEqual(
            CATALOG.best_thumbnail(entry),
            "https://img.example/large.jpg",
        )

    def test_thumbnail_requires_an_array(self):
        self.assertEqual(CATALOG.best_thumbnail({"thumbnails": None}), "")

    def test_natural_sort_handles_numeric_and_text_suffixes(self):
        paths = [
            Path("wsilt10.json"),
            Path("wsilt-extra.json"),
            Path("wsilt2.json"),
            Path("wsilt1.json"),
        ]
        result = sorted(paths, key=CATALOG.natural_key)
        self.assertEqual(
            [path.name for path in result],
            ["wsilt1.json", "wsilt2.json", "wsilt10.json", "wsilt-extra.json"],
        )


if __name__ == "__main__":
    unittest.main()
