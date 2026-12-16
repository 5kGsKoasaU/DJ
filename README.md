# DJ

DJ is a browser-based virtual room with three connected mini-apps: a music player, a wardrobe, and a UFO catcher.

## Run locally

From the repository root:

```bash
python -m http.server 8000
```

Open http://localhost:8000/. Use an HTTP server rather than opening the HTML files with `file://`.

## Project structure

- `index.html` — standard entry point; redirects to `pages/room.html`.
- `pages/room.html` — standalone room and integration host.
- `pages/music-player.html`, `pages/dress-up.html`, `pages/ufo-catcher.html` — the three standalone mini-apps.
- `index-blogger.html` — legacy Blogger wrapper; not part of the current local-first work.
- `data/` and `assets/` — catalogues, JSON data, and media used by the room and apps.
- `scripts/` — data-generation and maintenance scripts.
- `tests/` and `.github/workflows/` — automated repository checks.

## Documentation

- [Repository guide](docs/REPOSITORY-GUIDE.md) — concise map of source files, data, scripts, and workflows.
- [Hosting-independent architecture](docs/HOSTING-INDEPENDENT-ARCHITECTURE.md) — current structure, decisions, and local verification status.
- [Room dependencies](docs/ROOM-DEPENDENCIES.md) — room/app messaging, shared audio, and saved-state contracts.
- [Smule metadata editing](data/playlists/SMULE-METADATA.md) — how to refresh the source playlist and maintain manual metadata.

The room is still a single HTML application; the proposed JavaScript module split has not been implemented and is not a current prerequisite.
