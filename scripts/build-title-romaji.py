#!/usr/bin/env python3
"""Generate Hepburn romanization for Japanese video titles.

Run from the repository root:
    python -m pip install -r scripts/requirements-uploader-romaji.txt
    python scripts/build-title-romaji.py

The output is keyed by YouTube video ID and is used only for search. Original
catalogue titles remain untouched.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from pykakasi import kakasi

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data" / "playlists" / "jp-song-catalog.json"
OUTPUT = ROOT / "data" / "playlists" / "title-romaji.json"
JAPANESE_KANA_RE = re.compile(r"[\u3040-\u30ff\uff66-\uff9f]")


def has_japanese_kana(value: str) -> bool:
    """Return whether text contains hiragana or katakana, including half-width."""
    return bool(JAPANESE_KANA_RE.search(unicodedata.normalize("NFKC", value)))


def main() -> None:
    if not CATALOGUE.is_file():
        raise SystemExit(f"Catalogue not found: {CATALOGUE}")

    data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    songs = data.get("songs") if isinstance(data, dict) else None
    if not isinstance(songs, list):
        raise SystemExit("The JP song catalogue has no valid songs array.")

    existing: dict[str, str] = {}
    if OUTPUT.is_file():
        try:
            old_data = json.loads(OUTPUT.read_text(encoding="utf-8"))
            existing = old_data.get("titleRomaji", {}) if isinstance(old_data, dict) else {}
            if not isinstance(existing, dict):
                existing = {}
        except (json.JSONDecodeError, OSError):
            existing = {}

    converter = kakasi()
    readings: dict[str, str] = {}
    for song in songs:
        if not isinstance(song, dict):
            continue
        video_id = str(song.get("videoId") or song.get("id") or "").strip()
        title = str(song.get("title") or "").strip()
        if not video_id or not title:
            continue

        # Kana is a reliable signal that the title contains Japanese. Preserve
        # existing curated readings for titles without kana, but do not guess
        # readings for CJK-only text.
        if not has_japanese_kana(title):
            if video_id in existing and str(existing[video_id]).strip():
                readings[video_id] = str(existing[video_id]).strip()
            continue

        try:
            reading = "".join(
                part.get("hepburn", "")
                for part in converter.convert(unicodedata.normalize("NFKC", title))
            ).strip()
        except Exception as exc:
            print(f"Skipped {video_id} ({title!r}): {exc}")
            continue
        if reading:
            readings[video_id] = reading

    result = {"version": 1, "titleRomaji": readings}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")
    temporary.write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    temporary.replace(OUTPUT)

    print(f"Created {OUTPUT.relative_to(ROOT)}")
    print(f"Japanese video titles romanized: {len(readings):,}")


if __name__ == "__main__":
    main()
