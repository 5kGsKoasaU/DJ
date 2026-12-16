# Repository guide

This document is a short map of the files that make up DJ. It describes the current repository, not a proposed future layout.

## Application

| Path | Role |
|---|---|
| `index.html` | Standard entry point; redirects to `pages/room.html`. |
| `pages/room.html` | Standalone virtual room, shared state, audio coordination, and host for the mini-apps. |
| `pages/music-player.html` | Music library, playlists, queue, and playback interface. |
| `pages/dress-up.html` | Wardrobe and NPC outfit selection. |
| `pages/ufo-catcher.html` | Arcade game and prize scrapbook. |
| `index-blogger.html` | Legacy Blogger-specific wrapper. Parked while local-first behaviour is checked. |

The room and mini-apps are separate HTML documents. The room opens the mini-app pages in iframes; the app pages can also be opened directly. Their integration contracts are described in [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md).

## Repository map

- `assets/` — audio and other project-owned media.
- `data/images/` — artwork, gift/prize, and oshi catalogues.
- `data/playlists/` — music catalogues and source data.
- `docs/` — the current architecture and maintenance notes.
- `references/` — historical Blogger/theme sources and archived cleanup notes. These are not the active standalone room source.
- `scripts/` — Python generators for album, Japanese-song, Smule, and romanization data.
- `tests/` — Python tests and the local HTTP-delivery smoke test.
- `.github/workflows/` — repository checks and data-generation workflows.

## Data ownership

Some files under `data/playlists/` are source inputs; others are generated outputs. In general, edit the source input and run its generator rather than hand-editing generated catalogues.

| Data | Purpose |
|---|---|
| `albums.txt` → `albums.json` | Album list and generated catalogue. |
| `wsilt1.json`, `wsilt2.json` → `jp-song-catalog.json` | Japanese-song archive source and generated catalogue. |
| `jp-song-unavailable-resolved.json` → `jp-song-unavailable-active.json` | Manually resolved entries and generated active unavailable list. |
| `smule.json` + `smule-metadata.json` → `smule-catalog.json` | Smule playlist export, manual metadata, and generated display catalogue. |
| `livestream.json`, `utbep.json`, `spotifywrapped.json`, `JPtop100.json` | Runtime playlist and music data. |
| `artrepo.json`, `gft.json`, `oshirepo.json` | Room artwork and prize data. |

See [SMULE-METADATA.md](../data/playlists/SMULE-METADATA.md) for the Smule-specific workflow.

## Scripts and automation

The generators in `scripts/` build album, Japanese-song, unavailable-video, Smule, and romanization catalogues. Their matching workflows are in `.github/workflows/`.

The repository-check workflow runs the Python tests, validates generated data and JSON, and syntax-checks inline JavaScript. The local HTTP test checks that the root entry, room/app pages, JSON files, and audio assets are served successfully.

These checks do not simulate a browser. They do not prove that room interactions, iframe messaging, pet movement, responsive layout, or audio playback work correctly.

## Runtime dependencies and saved data

The app is served as static HTML, CSS, JavaScript, JSON, and media. YouTube embeds and Google-hosted fonts/services remain external dependencies. The room and apps use browser storage for user state; browser storage is scoped to the site's origin, so changing domains does not automatically carry saved data across.

A Google YouTube Data API key is present in the public livestream data and is therefore visible to visitors. Its restrictions and quota must be managed in Google Cloud; repository code cannot verify those settings.

For current runtime contracts, see [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md). For hosting decisions and local verification, see [HOSTING-INDEPENDENT-ARCHITECTURE.md](HOSTING-INDEPENDENT-ARCHITECTURE.md).
