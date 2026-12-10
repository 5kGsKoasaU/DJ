from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build-albums.py"
SPEC = importlib.util.spec_from_file_location("build_albums", SCRIPT)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(BUILDER)


class AlbumBuildTests(unittest.TestCase):
    def build_from_text(self, source: str):
        temporary = tempfile.TemporaryDirectory()
        path = Path(temporary.name) / "albums.txt"
        path.write_text(source, encoding="utf-8")
        try:
            return BUILDER.build_albums(path)
        finally:
            temporary.cleanup()

    def test_ignores_example_directive_comment(self):
        result = self.build_from_text(
            "# Example: nonfavorite|Album Name|Artist Name\n"
            "a1B2c3D4e5F|Track One|Album One|Artist One\n"
        )
        self.assertEqual(len(result["albums"]), 1)
        self.assertTrue(result["albums"][0]["favorite"])

    def test_applies_matching_nonfavorite_directive(self):
        result = self.build_from_text(
            "# nonfavorite|Album One|Artist One\n"
            "a1B2c3D4e5F|Track One|Album One|Artist One\n"
        )
        self.assertFalse(result["albums"][0]["favorite"])

    def test_rejects_nonfavorite_directive_for_unknown_album(self):
        with self.assertRaisesRegex(ValueError, "does not match an album"):
            self.build_from_text(
                "# nonfavorite|Missing Album|Missing Artist\n"
                "a1B2c3D4e5F|Track One|Album One|Artist One\n"
            )

    def test_rejects_duplicate_video_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate video ID"):
            self.build_from_text(
                "a1B2c3D4e5F|Track One|Album One|Artist One\n"
                "a1B2c3D4e5F|Track Two|Album Two|Artist Two\n"
            )


if __name__ == "__main__":
    unittest.main()
