# DJ

A browser-based virtual room with three mini-apps: music player, wardrobe, and UFO catcher.

## Run locally

From the repository root:

```bash
python -m http.server 8000
```

Open http://localhost:8000/. Use HTTP rather than `file://`.

## Main files

- `index.html` — local entry point.
- `pages/room.html` — room and mini-app host.
- `pages/music-player.html`, `pages/dress-up.html`, `pages/ufo-catcher.html` — standalone mini-apps.
- `data/` and `assets/` — runtime data and media.
- `scripts/` — catalogue generators.
- `tests/` — automated checks.
- `index-blogger.html` — parked legacy Blogger wrapper.

## Notes

- [Architecture and current decisions](docs/HOSTING-INDEPENDENT-ARCHITECTURE.md)
- [Repository map and data generation](docs/REPOSITORY-GUIDE.md)
- [Room/app runtime contracts](docs/ROOM-DEPENDENCIES.md)
- [Smule catalogue editing](data/playlists/SMULE-METADATA.md)
- [Historical room cleanup archive](references/archive/ROOM-cleanup-archive-2026-12-04.md)

The room remains a single HTML document. A JavaScript module split is not currently implemented or required.
