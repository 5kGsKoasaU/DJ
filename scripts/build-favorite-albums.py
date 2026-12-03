#!/usr/bin/env python3
"""Build favorite-albums.json directly from yt-dlp's pipe-delimited text file.

Expected columns:
    video_id|song_title|album|artist

The text file is the only input. Playlist order determines each album's
track order and track numbers.
"""

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "playlists" / "favorite-albums.txt"
DEFAULT_OUTPUT = ROOT / "data" / "playlists" / "favorite-albums.json"
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def build_albums(path):
    albums = OrderedDict()
    seen_ids = set()

    # Input is UTF-8; keep punctuation and non-ASCII characters intact.
    text = path.read_text(encoding="utf-8-sig")

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        if not raw_line.strip():
            continue

        columns = raw_line.split("|", 3)
        if len(columns) != 4:
            raise ValueError(
                f"{path.name}:{line_number}: expected video_id|song_title|album|artist"
            )

        video_id, title, album_title, artist = (column.strip() for column in columns)

        if not VIDEO_ID.fullmatch(video_id):
            raise ValueError(f"{path.name}:{line_number}: invalid YouTube video ID: {video_id!r}")
        if not title or not album_title or not artist:
            raise ValueError(f"{path.name}:{line_number}: title, album, and artist cannot be blank")
        if video_id in seen_ids:
            raise ValueError(f"{path.name}:{line_number}: duplicate video ID: {video_id}")
        seen_ids.add(video_id)

        if album_title not in albums:
            albums[album_title] = {
                "title": album_title,
                "artist": artist,
                "image": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
                "songs": [],
            }

        songs = albums[album_title]["songs"]
        songs.append({
            "videoId": video_id,
            "title": title,
            "artist": artist,
            "trackNumber": len(songs) + 1,
        })

    if not albums:
        raise ValueError(f"No album entries found in {path}")

    return {"albums": list(albums.values())}


def main():
    parser = argparse.ArgumentParser(
        description="Convert favorite-albums.txt into favorite-albums.json."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="yt-dlp text file")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="output JSON file")
    args = parser.parse_args()

    try:
        result = build_albums(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_suffix(args.output.suffix + ".tmp")
        temporary.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(args.output)

        song_count = sum(len(album["songs"]) for album in result["albums"])
        print(f"Created {args.output}")
        print(f"{len(result['albums'])} albums, {song_count} songs")
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
