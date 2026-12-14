# DJ

A browser-based virtual room with connected mini-applications, media libraries, game features and generated data catalogues. The current version is Blogger-hosted; the project is being made hosting-independent so it can run as an ordinary static web app.

## Documentation

- [Repository Guide](docs/REPOSITORY-GUIDE.md) — complete repository map, file inventory, data/script/workflow roles and publishing model.
- [Room Dependencies](docs/ROOM-DEPENDENCIES.md) — current room runtime, app integrations, lifecycle and shared-state contracts.
- [Room Module Architecture](docs/ROOM-MODULE-ARCHITECTURE.md) — proposed future room-module boundaries and migration plan.
- [Hosting-Independent Architecture](docs/HOSTING-INDEPENDENT-ARCHITECTURE.md) — staged plan for a portable static app, standalone room, dual-mode mini-apps, portable paths and user-data migration.

## Main source files

- `pages/room.html` — standalone virtual-room application and host for the mini-apps.
- `index.html` — root entry point that redirects to `pages/room.html`.
- `index-blogger.html` — compact Blogger room-only wrapper based on `references/SWITCH1123-1817.html`; fetches the standalone room and mounts it in one iframe, with Blogger-specific mini-app loading.
- `references/ROOM.html` — historical Blogger-compatible room source.
- `references/MAIN.html` — Blogger theme/template source.
- `pages/music-player.html` — music player.
- `pages/dress-up.html` — wardrobe / outfit editor.
- `pages/ufo-catcher.html` — UFO catcher arcade and prize scrapbook.

The current Blogger version remains the fallback during the portability work. No single hosting provider is assumed as the permanent deployment target; GitHub Pages is not required.
