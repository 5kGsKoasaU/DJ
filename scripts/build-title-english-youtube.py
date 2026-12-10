#!/usr/bin/env python3
"""Collect explicitly supplied English YouTube title localizations.

This script does not translate titles and deliberately does not use
snippet.localized, because YouTube may fall back to the video's default title.
It reads only explicit English entries from the video's localizations map.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/playlists/jp-song-catalog.json"
OUTPUT = ROOT / "data/playlists/title-english.json"
API = "https://youtube.googleapis.com/youtube/v3/videos"
USER_AGENT = "DJ-Music-Archive/1.0 (English title metadata lookup)"
BATCH_SIZE = 50


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def english_localized_title(video: dict, original_title: str) -> str:
    """Return a title only when it exists in explicit English localizations."""
    localizations = video.get("localizations")
    if not isinstance(localizations, dict):
        return ""

    # Prefer a generic English entry, then US English, then other English
    # regional variants in a stable order. Never inspect snippet.localized:
    # that field silently falls back to the default-language title.
    language_keys = [
        key for key in localizations
        if isinstance(key, str) and key.lower().split("-", 1)[0] == "en"
    ]
    language_keys.sort(
        key=lambda key: (
            0 if key.lower() == "en" else
            1 if key.lower() == "en-us" else 2,
            key.lower(),
        )
    )

    for language in language_keys:
        entry = localizations.get(language)
        if not isinstance(entry, dict):
            continue
        value = entry.get("title")
        if not isinstance(value, str):
            continue
        value = value.strip()
        if value and value != original_title.strip():
            return value
    return ""


def fetch_videos(video_ids: list[str], api_key: str) -> dict[str, dict]:
    query = urlencode({
        "part": "snippet,localizations",
        "id": ",".join(video_ids),
        "key": api_key,
        "fields": "items(id,snippet(title),localizations)",
    })
    request = Request(
        f"{API}?{query}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError(f"YouTube Data API lookup failed: {error}") from error

    items = payload.get("items") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return {}
    return {
        item["id"]: item for item in items
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--limit", type=int, default=50,
        help="maximum new Japanese-title lookups (0 = all remaining)",
    )
    parser.add_argument(
        "--delay", type=float, default=0.1,
        help="seconds between API batches",
    )
    args = parser.parse_args()
    if args.limit < 0 or args.delay < 0:
        parser.error("--limit and --delay must not be negative")

    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "YOUTUBE_API_KEY is missing. Add it as a GitHub Actions repository secret."
        )

    catalog = load_json(CATALOG, {})
    songs = catalog.get("songs", [])
    data = load_json(OUTPUT, {"version": 1, "titleEnglish": {}})
    translations = data.setdefault("titleEnglish", {})

    candidates = [
        song for song in songs
        if isinstance(song, dict)
        and isinstance(song.get("videoId"), str)
        and song.get("videoId")
        and isinstance(song.get("title"), str)
        and re.search(r"[\u3040-\u30ff\u3400-\u9fff]", song["title"])
        and song["videoId"] not in translations
    ]
    if args.limit:
        candidates = candidates[:args.limit]

    found = 0
    checked = 0
    samples = []
    for offset in range(0, len(candidates), BATCH_SIZE):
        batch = candidates[offset:offset + BATCH_SIZE]
        videos = fetch_videos([song["videoId"] for song in batch], api_key)
        checked += len(batch)

        for song in batch:
            video = videos.get(song["videoId"])
            if not video:
                continue
            value = english_localized_title(video, song["title"])
            if value:
                translations[song["videoId"]] = value
                found += 1
                if len(samples) < 15:
                    samples.append((song["title"], value))

        if args.delay and offset + BATCH_SIZE < len(candidates):
            time.sleep(args.delay)

    data["version"] = 1
    data["titleEnglish"] = translations
    OUTPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Checked: {checked}")
    print(f"Explicit English localizations found: {found}")
    print(f"Total saved English titles: {len(translations)}")
    for original, localized in samples:
        print(f"- {original} -> {localized}")


if __name__ == "__main__":
    main()
