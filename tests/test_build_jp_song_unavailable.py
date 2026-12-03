from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build-jp-song-unavailable.py"
SPEC = importlib.util.spec_from_file_location("build_jp_song_unavailable", SCRIPT)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(BUILDER)


class UnavailableBuildTests(unittest.TestCase):
    def test_filters_resolved_ids_and_preserves_source_order_and_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.json"
            resolved = root / "resolved.json"
            output = root / "active.json"
            source.write_text(json.dumps([
                "a1B2c3D4e5F",
                "b1C2d3E4f5G",
                "c1D2e3F4g5H",
            ]), encoding="utf-8")
            resolved.write_text(json.dumps({"videos": [
                {
                    "video_id": "b1C2d3E4f5G",
                    "note": "Found a replacement upload.",
                    "alternative_link": "https://example.com/video",
                }
            ]}), encoding="utf-8")

            with patch.object(BUILDER, "SOURCE", source), \
                 patch.object(BUILDER, "RESOLVED", resolved), \
                 patch.object(BUILDER, "OUTPUT", output), \
                 patch.object(BUILDER, "ROOT", root):
                BUILDER.main()

            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8")),
                ["a1B2c3D4e5F", "c1D2e3F4g5H"],
            )
            self.assertEqual(
                json.loads(source.read_text(encoding="utf-8")),
                ["a1B2c3D4e5F", "b1C2d3E4f5G", "c1D2e3F4g5H"],
            )

    def test_deduplicates_ids_and_rejects_invalid_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.json"
            resolved = root / "resolved.json"
            output = root / "active.json"
            source.write_text(json.dumps(["a1B2c3D4e5F", "a1B2c3D4e5F"]), encoding="utf-8")
            resolved.write_text(json.dumps({"videos": [
                {"video_id": "a1B2c3D4e5F", "note": "", "alternative_link": ""}
            ]}), encoding="utf-8")

            with patch.object(BUILDER, "SOURCE", source), \
                 patch.object(BUILDER, "RESOLVED", resolved), \
                 patch.object(BUILDER, "OUTPUT", output), \
                 patch.object(BUILDER, "ROOT", root):
                BUILDER.main()

            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8")),
                [],
            )

            source.write_text(json.dumps(["invalid"]), encoding="utf-8")
            with patch.object(BUILDER, "SOURCE", source), \
                 patch.object(BUILDER, "RESOLVED", resolved), \
                 patch.object(BUILDER, "OUTPUT", output), \
                 patch.object(BUILDER, "ROOT", root):
                with self.assertRaises(ValueError):
                    BUILDER.main()

    def test_rejects_non_string_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "resolved.json"
            path.write_text(json.dumps({
                "videos": [{"video_id": "a1B2c3D4e5F", "title": 123}]
            }), encoding="utf-8")
            with self.assertRaises(ValueError):
                BUILDER.read_video_ids(path, resolved_file=True)


if __name__ == "__main__":
    unittest.main()
