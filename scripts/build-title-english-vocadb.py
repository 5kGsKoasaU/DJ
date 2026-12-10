#!/usr/bin/env python3
"""Collect explicitly recorded English song names from VocaDB by exact YouTube PV ID.

This does not translate titles. It only imports an English-language name already
recorded on the matching VocaDB song entry. Unmatched or unlocalized songs are
left blank. Existing titleEnglish entries are preserved.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/playlists/jp-song-catalog.json"
OUTPUT = ROOT / "data/playlists/title-english.json"
API = "https://vocadb.net/api/songs/byPv"
USER_AGENT = "DJ-Music-Archive/1.0 (English title metadata lookup)"


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def english_name(song: dict, video_id: str, payload: dict) -> str:
    """Return only a VocaDB name explicitly marked as English."""
    pvs = payload.get("pvs")
    if not isinstance(pvs, list):
        return ""

    # Guard against any unexpected or malformed response that does not point
    # back to the exact YouTube video ID requested.
    exact_video = any(
        isinstance(pv, dict)
        and pv.get("service") == "Youtube"
        and pv.get("pvId") == video_id
        for pv in pvs
    )
    if not exact_video:
        return ""

    names = payload.get("names")
    if isinstance(names, list):
        for item in names:
            if (
                isinstance(item, dict)
                and item.get("language") == "English"
                and isinstance(item.get("value"), str)
            ):
                value = item["value"].strip()
                if value and value != song.get("title", "").strip():
                    return value

    # Some entries have English as their primary/default name rather than
    # listing it as a separate localized name.
    if payload.get("defaultNameLanguage") == "English":
        value = str(payload.get("defaultName") or payload.get("name") or "").strip()
        if value and value != song.get("title", "").strip():
            return value

    return ""


def fetch_song(video_id: str) -> dict | None:
    query = urlencode({
        "pvService": "Youtube",
        "pvId": video_id,
        "lang": "English",
        "fields": "Names,PVs",
    })
    request = Request(
        f"{API}?{query}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data if isinstance(data, dict) else None
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    except (TimeoutError, URLError, json.JSONDecodeError) as error:
        raise RuntimeError(f"VocaDB lookup failed for {video_id}: {error}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=25,
                        help="maximum new Japanese-title lookups (0 = all)")
    parser.add_argument("--delay", type=float, default=0.25,
                        help="seconds between API requests")
    args = parser.parse_args()
    if args.limit < 0 or args.delay < 0:
        parser.error("--limit and --delay must not be negative")

    catalog = load_json(CATALOG, {})
    songs = catalog.get("songs", [])
    data = load_json(OUTPUT, {"version": 1, "titleEnglish": {}})
    translations = data.setdefault("titleEnglish", {})

    candidates = [
        song for song in songs
        if isinstance(song, dict)
        and song.get("videoId")
        and song.get("title")
        and re.search(r"[\\u3040-\\u30ff\\u3400-\\u9fff]", song["title"])
        and song["videoId"] not in translations
    ]
    if args.limit:
        candidates = candidates[:args.limit]

    found = 0
    checked = 0
    samples = []
    for song in candidates:
        video_id = song["videoId"]
        payload = fetch_song(video_id)
        checked += 1
        if payload:
            value = english_name(song, video_id, payload)
            if value:
                translations[video_id] = value
                found += 1
                if len(samples) < 15:
                    samples.append((song["title"], value))
        if args.delay:
            time.sleep(args.delay)

    data["version"] = 1
    data["titleEnglish"] = translations
    OUTPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )

    print(f"Checked: {checked}")
    print(f"English names found: {found}")
    print(f"Total saved English names: {len(translations)}")
    for original, translated in samples:
        print(f"- {original} -> {translated}")


if __name__ == "__main__":
    main()
