#!/usr/bin/env python3
"""Filter resolved video IDs from the JP unavailable-video list.

Run from the repository root:
    python scripts/build-jp-song-unavailable.py

Edit jp-song-unavailable-resolved.json to mark videos as resolved.
The source unavailable list is never modified.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST_DIR = ROOT / "data" / "playlists"
SOURCE = PLAYLIST_DIR / "jp-song-unavailable.json"
RESOLVED = PLAYLIST_DIR / "jp-song-unavailable-resolved.json"
OUTPUT = PLAYLIST_DIR / "jp-song-unavailable-active.json"

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def read_video_ids(path: Path, *, resolved_file: bool = False) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if resolved_file:
        if not isinstance(data, dict) or not isinstance(data.get("videos"), list):
            raise ValueError(
                f"{path.name} must contain an object with a 'videos' array."
            )
        entries = data["videos"]
        ids = []
        seen = set()
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"Each entry in {path.name} must be an object.")
            identifier = str(entry.get("video_id", "")).strip()
            if not VIDEO_ID_RE.fullmatch(identifier):
                raise ValueError(
                    f"Invalid YouTube video ID in {path.name}: {entry.get('video_id')!r}"
                )
            for field in ("title", "uploader", "note", "alternative_link"):
                if field in entry and not isinstance(entry[field], str):
                    raise ValueError(
                        f"{field!r} must be a string for video {identifier} in {path.name}."
                    )
            if identifier not in seen:
                ids.append(identifier)
                seen.add(identifier)
        return ids

    if not isinstance(data, list):
        raise ValueError(f"{path.name} must contain a JSON array of YouTube video IDs.")

    ids = []
    seen = set()
    for value in data:
        identifier = str(value).strip()
        if not VIDEO_ID_RE.fullmatch(identifier):
            raise ValueError(f"Invalid YouTube video ID in {path.name}: {value!r}")
        if identifier not in seen:
            ids.append(identifier)
            seen.add(identifier)
    return ids


def main() -> None:
    unavailable_ids = read_video_ids(SOURCE)
    resolved_ids = set(read_video_ids(RESOLVED, resolved_file=True))
    active_ids = [
        identifier for identifier in unavailable_ids
        if identifier not in resolved_ids
    ]

    temporary = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")
    temporary.write_text(
        json.dumps(active_ids, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(OUTPUT)

    print(f"Active unavailable videos: {len(active_ids):,}")
    print(f"Resolved videos: {len(unavailable_ids) - len(active_ids):,}")
    print(f"Created {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
