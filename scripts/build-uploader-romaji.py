#!/usr/bin/env python3
"""Generate uploader/channel Hepburn romanization on demand.

Run manually from the repository root:
    python -m pip install -r scripts/requirements-uploader-romaji.txt
    python scripts/build-uploader-romaji.py

Reads the existing JP song catalogue and writes only
data/playlists/uploader-romaji.json. It does not rebuild or modify the song
catalogue or any source playlist.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from pykakasi import kakasi

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data" / "playlists" / "jp-song-catalog.json"
OUTPUT = ROOT / "data" / "playlists" / "uploader-romaji.json"
JAPANESE_KANA_RE = re.compile(r"[\u3040-\u30ff\uff66-\uff9f]")
SPECIAL_READINGS = {
    "髥莏": "Kyozou",
    "x髥莏": "Kyozou",
    "ﾀﾄ": "tato",
}


def has_japanese_kana(value: str) -> bool:
    # NFKC converts half-width katakana (ﾀﾄ) to ordinary katakana (タト).
    return bool(JAPANESE_KANA_RE.search(unicodedata.normalize("NFKC", value)))


def main() -> None:
    if not CATALOGUE.is_file():
        raise SystemExit(f"Catalogue not found: {CATALOGUE}")

    data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    songs = data.get("songs") if isinstance(data, dict) else None
    if not isinstance(songs, list):
        raise SystemExit("The JP song catalogue has no valid songs array.")

    existing = {}
    if OUTPUT.is_file():
        try:
            old_data = json.loads(OUTPUT.read_text(encoding="utf-8"))
            existing = old_data.get("uploaderRomaji", {}) if isinstance(old_data, dict) else {}
            if not isinstance(existing, dict):
                existing = {}
        except (json.JSONDecodeError, OSError):
            existing = {}

    names = set()
    for song in songs:
        if not isinstance(song, dict):
            continue
        name = str(song.get("channel") or song.get("uploader") or "").strip()
        # Pick up kana-bearing Japanese names (including half-width katakana).
        # Preserve previously curated kanji-only Japanese entries, but do not
        # guess readings for newly encountered CJK-only names such as Chinese.
        if name and (has_japanese_kana(name) or name in existing or name in SPECIAL_READINGS):
            names.add(name)

    converter = kakasi()
    readings: dict[str, str] = dict(existing)
    readings.update({name: reading for name, reading in SPECIAL_READINGS.items()})
    for name in sorted(names, key=str.casefold):
        if name in SPECIAL_READINGS:
            continue
        try:
            reading = "".join(
                part.get("hepburn", "")
                for part in converter.convert(
                    unicodedata.normalize("NFKC", name)
                )
            ).strip()
        except Exception as exc:
            print(f"Skipped {name!r}: {exc}")
            continue
        if reading:
            readings[name] = reading

    result = {
        "version": 1,
        "uploaderRomaji": readings,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")
    temporary.write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    temporary.replace(OUTPUT)

    print(f"Created {OUTPUT.relative_to(ROOT)}")
    print(f"Japanese uploader/channel names found: {len(names):,}")
    print(f"Romanizations generated: {len(readings):,}")


if __name__ == "__main__":
    main()
