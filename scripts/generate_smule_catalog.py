#!/usr/bin/env python3
"""Build the Smule display catalog while preserving hand-maintained metadata."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST = ROOT / "data/playlists/smule.json"
METADATA = ROOT / "data/playlists/smule-metadata.json"
OUTPUT = ROOT / "data/playlists/smule-catalog.json"


def read_json(path, default):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def main():
    playlist = read_json(PLAYLIST, {})
    metadata = read_json(METADATA, {"videos": {}})
    manual = metadata.get("videos", {})
    if not isinstance(manual, dict):
        raise ValueError("smule-metadata.json must contain a 'videos' object.")

    videos = []
    seen = set()
    for source_index, entry in enumerate(playlist.get("entries", [])):
        if not isinstance(entry, dict):
            continue
        video_id = str(entry.get("id") or "").strip()
        if not video_id or video_id in seen:
            continue
        seen.add(video_id)
        thumbnails = entry.get("thumbnails") or []
        image = ""
        if thumbnails:
            image = str((thumbnails[-1] or {}).get("url") or "")
        custom = manual.get(video_id, {})
        if not isinstance(custom, dict):
            custom = {}
        videos.append({
            "videoId": video_id,
            "title": str(entry.get("title") or "UNKNOWN VIDEO"),
            "image": image,
            "singers": [
                str(name).strip()
                for name in custom.get("singers", [])
                if str(name).strip()
            ] if isinstance(custom.get("singers"), list) else [],
            "hqImage": str(custom.get("hqImage") or ""),
            "smuleUrl": str(custom.get("smuleUrl") or ""),
            "uploadDate": str(custom.get("uploadDate") or ""),
            "_sourceIndex": source_index,
        })

    def sort_key(video):
        match = re.match(r"^\s*(\d+)\b", video["title"])
        number = int(match.group(1)) if match else -1
        return (-number, video["_sourceIndex"])

    videos.sort(key=sort_key)
    for video in videos:
        video.pop("_sourceIndex", None)

    OUTPUT.write_text(
        json.dumps({"videos": videos}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {OUTPUT.relative_to(ROOT)} with {len(videos)} videos.")


if __name__ == "__main__":
    main()
