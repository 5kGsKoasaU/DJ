#!/usr/bin/env python3
"""Build the compact JP song catalogue from every data/playlists/wsilt*.json file.

Run from the repository root:
    python scripts/build-jp-song-catalog.py

Uploader romaji is generated separately by scripts/build-uploader-romaji.py
and is never part of this catalogue build. Source playlist JSON files are
never modified. Duplicate YouTube video IDs keep
their first occurrence in natural filename order. Entries without a title are
kept as UNKNOWN SONG so they remain searchable by channel/uploader and playable.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST_DIR = ROOT / "data" / "playlists"
OUTPUT = PLAYLIST_DIR / "jp-song-catalog.json"
UNAVAILABLE_OUTPUT = PLAYLIST_DIR / "jp-song-unavailable.json"


def natural_key(path: Path):
    return [
        (1, int(part)) if part.isdigit() else (0, part.lower())
        for part in re.split(r"(\d+)", path.name)
    ]


VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def video_id(entry: dict) -> str:
    value = str(entry.get("id") or "").strip()
    if VIDEO_ID_RE.fullmatch(value):
        return value
    url = str(entry.get("url") or "").strip()
    try:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            return ""
        host = (parsed.hostname or "").lower()
        identifier = ""
        if host == "youtu.be":
            identifier = parsed.path.strip("/").split("/")[0]
        elif host == "youtube.com" or host.endswith(".youtube.com"):
            if parsed.path == "/watch":
                identifier = parse_qs(parsed.query).get("v", [""])[0]
            else:
                parts = [part for part in parsed.path.split("/") if part]
                if len(parts) > 1 and parts[0] in {"embed", "shorts", "live"}:
                    identifier = parts[1]
        return identifier if VIDEO_ID_RE.fullmatch(identifier) else ""
    except Exception:
        pass
    return ""


def upload_date(entry: dict) -> str:
    value = entry.get("upload_date") or entry.get("uploadDate") or ""
    if value:
        return str(value).strip()
    stamp = entry.get("timestamp")
    if stamp:
        try:
            return datetime.fromtimestamp(
                float(stamp), timezone.utc
            ).strftime("%Y%m%d")
        except (OSError, TypeError, ValueError, OverflowError):
            pass
    return ""


def best_thumbnail(entry: dict) -> str:
    thumbnails = entry.get("thumbnails")
    if not isinstance(thumbnails, list):
        return ""
    valid = [
        item
        for item in thumbnails
        if isinstance(item, dict) and isinstance(item.get("url"), str)
    ]
    if not valid:
        return ""
    def width(item: dict) -> int:
        try:
            return int(item.get("width") or 0)
        except (TypeError, ValueError, OverflowError):
            return 0

    best = max(valid, key=width)
    return best["url"]


def main():
    source_files = sorted(PLAYLIST_DIR.glob("wsilt*.json"), key=natural_key)
    if not source_files:
        raise SystemExit("No wsilt*.json source files found in data/playlists/")

    # Source playlist exports may omit dates that were present in an older
    # catalogue. Preserve those dates for matching video IDs on rebuild.
    existing_upload_dates = {}
    if OUTPUT.is_file():
        try:
            previous = json.loads(OUTPUT.read_text(encoding="utf-8"))
            previous_songs = previous.get("songs", []) if isinstance(previous, dict) else []
            if isinstance(previous_songs, list):
                for song in previous_songs:
                    if not isinstance(song, dict):
                        continue
                    identifier = str(song.get("videoId") or "").strip()
                    date = str(song.get("uploadDate") or "").strip()
                    if identifier and date:
                        existing_upload_dates[identifier] = date
        except (json.JSONDecodeError, OSError):
            pass

    seen = set()
    unavailable_ids = []
    songs = []
    source_counts = []

    for path in source_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("entries", []) if isinstance(data, dict) else []
        if not isinstance(entries, list):
            print(f"Skipping {path.name}: no entries array")
            continue

        kept = duplicates = 0
        for item in entries:
            if not isinstance(item, dict):
                continue
            identifier = video_id(item)
            if not identifier or identifier in seen:
                if identifier:
                    duplicates += 1
                continue
            seen.add(identifier)
            kept += 1
            if not str(item.get("title") or "").strip():
                unavailable_ids.append(identifier)
            channel = str(item.get("channel") or "").strip()
            uploader = str(item.get("uploader") or "").strip()
            title = str(item.get("title") or "").strip() or "UNKNOWN SONG"
            song = {
                "videoId": identifier,
                "title": title,
                "artist": channel or uploader,
                "channel": channel,
                "uploader": uploader,
                "image": best_thumbnail(item),
            }
            date = upload_date(item) or existing_upload_dates.get(identifier, "")
            if date:
                song["uploadDate"] = date
            songs.append(song)

        source_counts.append({
            "file": path.name,
            "entries": len(entries),
            "kept": kept,
            "duplicateVideoIds": duplicates,
        })

    if not songs:
        raise SystemExit("No valid YouTube video IDs were found; existing catalogue was left unchanged.")

    catalogue = {
        "version": 1,
        "uniqueSongCount": len(songs),
        "sources": [item["file"] for item in source_counts],
        "songs": songs,
    }
    temporary = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")
    temporary.write_text(
        json.dumps(catalogue, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    temporary.replace(OUTPUT)
    unavailable_output = OUTPUT.parent / UNAVAILABLE_OUTPUT.name
    unavailable_temporary = unavailable_output.with_suffix(unavailable_output.suffix + ".tmp")
    unavailable_temporary.write_text(
        json.dumps(sorted(set(unavailable_ids)), ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    unavailable_temporary.replace(unavailable_output)

    print(f"Created {OUTPUT.relative_to(ROOT)}")
    print(f"Created {unavailable_output.relative_to(ROOT)}")
    print(f"Unavailable video IDs: {len(set(unavailable_ids)):,}")
    print(f"Unique songs: {len(songs):,}")
    print(f"Sources: {len(source_counts)}")
    print(f"Duplicate video IDs skipped: {sum(x['duplicateVideoIds'] for x in source_counts):,}")
    print(f"Songs labelled UNKNOWN SONG: {sum(x['title'] == 'UNKNOWN SONG' for x in songs):,}")


if __name__ == "__main__":
    main()
