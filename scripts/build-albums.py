#!/usr/bin/env python3
"""Build albums.json from the manually maintained albums.txt file.

Track rows use:
    video_id|song_title|album|artist

An album can be excluded from favourites with one album-level directive:
    # nonfavorite|Album Title|Album Artist

Albums are favourites by default. Playlist order determines track order and
track numbers. Non-favourite albums remain in the full album catalogue.
"""

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "playlists" / "albums.txt"
DEFAULT_OUTPUT = ROOT / "data" / "playlists" / "albums.json"
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def album_key(title, artist):
    return (title.strip().casefold(), artist.strip().casefold())


def build_albums(path):
    albums = OrderedDict()
    nonfavorites = set()
    seen_ids = set()
    text = path.read_text(encoding="utf-8-sig")

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("#"):
            if line.lower().startswith("# nonfavorite|"):
                columns = line[1:].split("|")
                if len(columns) != 3:
                    raise ValueError(
                        f"{path.name}:{line_number}: expected # nonfavorite|Album Title|Album Artist"
                    )
                tag, album_title, artist = (column.strip() for column in columns)
                if tag.casefold() != "nonfavorite" or not album_title or not artist:
                    raise ValueError(
                        f"{path.name}:{line_number}: nonfavorite tag needs an album title and artist"
                    )
                key = album_key(album_title, artist)
                if key in nonfavorites:
                    raise ValueError(
                        f"{path.name}:{line_number}: duplicate nonfavorite tag for {album_title!r}"
                    )
                nonfavorites.add(key)
            continue

        columns = line.split("|", 3)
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
                "favorite": True,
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

    album_keys = {
        album_key(album["title"], album["artist"]): title
        for title, album in albums.items()
    }
    unknown_tags = nonfavorites.difference(album_keys)
    if unknown_tags:
        title, artist = sorted(unknown_tags)[0]
        raise ValueError(
            f"Nonfavorite tag does not match an album in the track list: {title!r} by {artist!r}"
        )

    for key in nonfavorites:
        albums[album_keys[key]]["favorite"] = False

    return {"albums": list(albums.values())}


def main():
    parser = argparse.ArgumentParser(description="Convert albums.txt into albums.json.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="album track text file")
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
        favorite_count = sum(album["favorite"] for album in result["albums"])
        print(f"Created {args.output}")
        print(f"{len(result['albums'])} albums, {song_count} songs")
        print(f"{favorite_count} favourites, {len(result['albums']) - favorite_count} non-favourites")
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
