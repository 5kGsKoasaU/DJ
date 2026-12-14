# DJ Repository Guide

> Repository-wide orientation for the DJ browser application and its current Blogger deployment.
> Reviewed against `main` at commit `17955bd94bcd84e83bf3109fda14aab2e09c61c7` (2026-12-15).
> This guide describes files that currently exist. Proposed room modules are documented separately and are not presented as implemented files.

## What this repository contains

DJ is a static, browser-based virtual room and collection of connected mini-applications. The current published version uses Blogger, but the project is being prepared to run as a hosting-independent static web application. The repository stores the HTML source documents, standalone app pages, data catalogues, media assets, generation scripts, automated checks and technical documentation.

The repository is a static, browser-first application rather than a bundled framework app. The standalone room is `pages/room.html`; the three mini-apps are separate HTML documents alongside it under `pages/`. `index.html` redirects to the room. `index-blogger.html` is a compact Blogger page wrapper based on `references/SWITCH1123-1817.html`. `references/ROOM.html` remains the historical Blogger-compatible source. There is no extracted `room.css` or `room-*.js` module set in the current tree.

## Start here

| If you want to... | Read / inspect |
|---|---|
| Understand the whole repository | This guide |
| Understand the live room's runtime dependencies and lifecycle | [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md) |
| Understand the proposed future room-module split | [ROOM-MODULE-ARCHITECTURE.md](ROOM-MODULE-ARCHITECTURE.md) |
| Understand the hosting-independent migration plan | [HOSTING-INDEPENDENT-ARCHITECTURE.md](HOSTING-INDEPENDENT-ARCHITECTURE.md) |
| Inspect the standalone room implementation | [pages/room.html](../pages/room.html) |
| Inspect the Blogger deployment copy | [index-blogger.html](../index-blogger.html) |
| Inspect the historical Blogger room source | [references/ROOM.html](../references/ROOM.html) |
| Inspect the Blogger theme/template source | [references/MAIN.html](../references/MAIN.html) |
| Inspect the music player | [pages/music-player.html](../pages/music-player.html) |
| Inspect the wardrobe / dress-up app | [pages/dress-up.html](../pages/dress-up.html) |
| Inspect the UFO catcher / arcade app | [pages/ufo-catcher.html](../pages/ufo-catcher.html) |
| Understand Smule metadata editing | [SMULE-METADATA.md](../data/playlists/SMULE-METADATA.md) |

## Repository map

### Root

- `README.md` — repository entry point and links to this documentation.
- `.github/workflows/` — GitHub Actions automation; see below.
- `assets/` — binary media used by the room and apps.
- `css/` — reserved for stylesheets; currently contains only `.gitkeep`.
- `data/` — JSON catalogues and source data consumed by the room/apps and generators.
- `docs/` — technical documentation.
- `pages/` — standalone room (`room.html`) and mini-app HTML documents.
- `index.html` — standard root entry point, redirecting to `pages/room.html`.
- `index-blogger.html` — Blogger-specific switcher/wrapper snippet.
- `references/` — Blogger/theme source and room source/reference snapshots.
- `scripts/` — Python data-generation and maintenance tools.
- `tests/` — Python unit tests for data-generation helpers.

### Documentation in `docs/`

- `docs/REPOSITORY-GUIDE.md` — this repository-wide map.
- `docs/ROOM-DEPENDENCIES.md` — current room runtime dependencies, app message protocol, persistence ownership and lifecycle contracts.
- `docs/ROOM-MODULE-ARCHITECTURE.md` — proposed future room-module extraction plan.
- `docs/HOSTING-INDEPENDENT-ARCHITECTURE.md` — staged plan for a portable static application and gradual transition away from Blogger-specific runtime dependencies.

### Main HTML documents

| File | Role | Status / relationship |
|---|---|---|
| `references/MAIN.html` | Blogger theme/template source | Blogger template, not a standalone mini-app. Contains Blogger template expressions and must be rendered by Blogger to behave as intended. |
| `pages/room.html` | Standalone virtual-room application | Clean host-independent base and source of truth for room application changes. Loads the three sibling mini-app pages and project data/assets via document-relative paths. |
| `index-blogger.html` | Blogger room-only wrapper | Small Blogger HTML snippet with one fullscreen room iframe. Fetches `pages/room.html` from jsDelivr, injects a `/pages/` base URL, and patches the three app launchers to fetch mini-app HTML into their iframes with `srcdoc`. No DAN/UFO switcher or local/GitHub source controls remain. This wrapper is Blogger-specific and is parked during local-first verification. |
| `references/ROOM.html` | Historical Blogger room source | Preserved reference/rollback copy; not the standalone base. |
| `references/ROOM_clean.html` | Cleaner room-source/reference copy | A reference/cleaned counterpart. Do not assume it is the deployed source or overwrite it without comparing the current room and its purpose. |
| `references/archive/ROOM-cleanup-archive-2026-12-04.md` | Historical cleanup notes | Archive/documentation, not runtime code. |

The repository has no extracted room stylesheet or implemented `room-core.js`, `room-audio.js`, `room-build.js`, `room-pets.js`, or `room-features.js`. Those names appear in the proposed architecture only.

### Standalone applications in `pages/`

These are real, existing HTML applications—not hypothetical room modules. The room navigates to these sibling pages in iframes; each page also supports its own UI and app-side logic.

| File | Purpose | Main integration |
|---|---|---|
| `pages/music-player.html` | Music library/player: yearly Wrapped, albums, favorite JP songs, JP archive, playlists, recents, queue and playback UI | Communicates with the room for readiness, playback/control requests, room video/player state and shared audio coordination. Loads playlist/catalogue JSON from `data/playlists/`; stores user library and related preferences in browser localStorage. |
| `pages/dress-up.html` | NPC wardrobe/outfit selection | Sends readiness and outfit-selection messages to the room; receives current outfit state. The room validates and applies outfit state to its NPC. |
| `pages/ufo-catcher.html` | UFO catcher arcade and prize scrapbook/collection | Loads prize catalogue data from `data/images/gft.json`; stores unlocked-prize state in browser localStorage and synchronizes it with the room through messages. |

The room/app message protocol and open/close lifecycle are documented in [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md). These app pages are not included in the proposed room module extraction table because they are separate documents with their own DOM and runtime.

### Data in `data/`

#### `data/playlists/`

| File | Role |
|---|---|
| `JPtop100.json` | JP Top 100 playlist data. |
| `albums.txt` | Human-maintained album track list and album-level `# nonfavorite|Title|Artist` directives used to generate the album JSON. `Blue Weekend` is currently marked non-favourite here. |
| `albums.json` | Generated album catalogue consumed by the music player. |
| `jp-song-catalog.json` | Generated consolidated Japanese-song catalogue built from the `wsilt*.json` source lists. Used by the music player and room integration. |
| `wsilt1.json`, `wsilt2.json` | Large source playlist/video-ID datasets used to build the JP song catalogue. |
| `jp-song-unavailable.json` | Generated list of JP-song video IDs whose source playlist entries have no title; created by `build-jp-song-catalog.py`. Do not hand-edit as the source of truth. |
| `jp-song-unavailable-resolved.json` | Manually maintained resolved-ID records (including notes and alternative links) used to exclude recovered videos from the active list. |
| `jp-song-unavailable-active.json` | Generated list formed by filtering resolved IDs out of `jp-song-unavailable.json`; consumed by the music player. |
| `spotifywrapped.json` | Yearly Spotify Wrapped-style song data. |
| `livestream.json` | Livestream/video entries used by room/player features. |
| `utbep.json` | Untalkative Bunny episode fallback playlist data. |
| `smule.json` | Smule playlist/source export. |
| `smule-metadata.json` | Hand-maintained Smule metadata keyed by video ID. |
| `smule-catalog.json` | Generated Smule display catalogue. Do not edit directly; see [SMULE-METADATA.md](../data/playlists/SMULE-METADATA.md). |
| `uploader-romaji.json` | Generated/curated uploader and channel romanization map. |
| `SMULE-METADATA.md` | Editing instructions for Smule metadata. |

#### `data/images/`

- `artrepo.json` — artwork repository/catalogue data used by the room's art feature.
- `gft.json` — gift/prize catalogue used by the UFO catcher and room integration.
- `oshirepo.json` — oshi/standee-related image data used by room features.

Treat JSON files as data contracts. Check their consuming page/script before changing key names or shapes.

### Media in `assets/`

| File | Role / status |
|---|---|
| `assets/audio/bgm/gymnopedieno1satie8bitclassics.m4a` | Room background music. |
| `assets/audio/bgm/nocturneop9no2chopin8bitclassics .m4a` | UFO catcher background music. The filename contains a space immediately before `.m4a`; its URL encodes that space as `%20`. |
| `assets/audio/smule/29 Go!!! GO.m4a` | Local track asset; not currently connected to the Smule catalogue playback path. |
| `assets/audio/smule/44 Komi san wa, Comyushou Desu ED2 TV Size.m4a` | Local track asset; not currently connected to the Smule catalogue playback path. |
| `assets/audio/smule/45 唱／Show Instrumental.m4a` | Local track asset; not currently connected to the Smule catalogue playback path. |
| `assets/audio/smule/46 ass #2 Aqua Terrarium.m4a` | Local track asset; not currently connected to the Smule catalogue playback path. |
| `assets/audio/ukulele/uk1.m4a` | Ukulele audio used by a room feature. |
| `assets/audio/sfx/.gitkeep` | Placeholder for future sound-effect assets. |
| `assets/audio/voice/.gitkeep` | Placeholder for future voice assets. |
| `assets/audio/smule/.gitkeep`, `assets/.gitkeep` | Directory placeholders. |

The standalone room and mini-app pages use project-relative paths for tracked local resources, with jsDelivr `@main` fallback loaders still present for JSON requests in the room, music player, and UFO catcher. `index-blogger.html` fetches the room and mini-app HTML from jsDelivr and mounts those documents into `iframe.srcdoc` with base URLs; this is a separate Blogger compatibility path, not the local/static runtime. The historical references and `ROOM_clean.html` are not the active standalone runtime. The UFO BGM filename contains a literal space before `.m4a`, encoded as `%20` in its URL; preserve that exact path unless both the file and every reference are deliberately renamed.

### Scripts in `scripts/`

| Script | Reads | Writes / purpose |
|---|---|---|
| `build-albums.py` | `data/playlists/albums.txt` | Generates `albums.json`. |
| `build-jp-song-catalog.py` | `wsilt*.json` source files plus the previous catalogue for upload-date preservation | Generates both `jp-song-catalog.json` and `jp-song-unavailable.json` (IDs for entries without titles). |
| `build-jp-song-unavailable.py` | Generated `jp-song-unavailable.json` and manually maintained `jp-song-unavailable-resolved.json` | Generates `jp-song-unavailable-active.json`. |
| `build-uploader-romaji.py` | `jp-song-catalog.json`, existing romanization data | Generates/updates `uploader-romaji.json`; requires the dependency in `requirements-uploader-romaji.txt`. |
| `generate_smule_catalog.py` | `smule.json`, `smule-metadata.json` | Generates `smule-catalog.json`. |
| `requirements-uploader-romaji.txt` | — | Python dependency list for uploader romanization generation. |

Run scripts from the repository root unless their own docstring says otherwise. Generated files should generally be changed through their source inputs and generator, not edited by hand.

### Tests and GitHub Actions

- `tests/test_build_albums.py` — tests album catalogue parsing and exclusion directives.
- `tests/test_build_jp_song_catalog.py` — tests JP catalogue-building helpers.
- `tests/test_build_jp_song_unavailable.py` — tests unavailable-video list helpers.
- `.github/workflows/repository-checks.yml` — compiles Python, runs unit tests, checks the JP song catalogue, generated unavailable-ID list and uploader-romaji outputs for drift, syntax-checks inline JavaScript in `pages/*.html` and `references/ROOM.html`, rebuilds the active unavailable list, validates JSON, and may commit the rebuilt active list on pushes to `main`.
- `.github/workflows/build-albums.yml` — regenerates `albums.json` when `albums.txt`, `scripts/build-albums.py` or the workflow itself changes, or when manually dispatched.
- `.github/workflows/generate-smule-catalog.yml` — regenerates the Smule catalogue when its source/metadata/script changes or when manually dispatched.
- `.github/workflows/generate-uploader-romaji.yml` — manually dispatched uploader romanization generation.

The automated checks do not replace browser testing. They do not prove Blogger rendering, room interactions, iframe lifecycle, responsive layout, media playback or app-to-room message behaviour. The inline-JavaScript syntax step deliberately excludes `references/MAIN.html` (Blogger template expressions require Blogger rendering) and does not currently syntax-check `references/ROOM_clean.html`. The test suite now includes album-generator tests, but there are still no dedicated Smule-generator unit tests.

## External runtime dependencies

- Google Fonts supplies Press Start 2P and the room's Japanese/symbol fonts; the Blogger theme also loads Jersey 25.
- The Blogger theme loads PhotoSwipe 5.4.2 from cdnjs for image viewing.
- YouTube embeds, thumbnails and channel/livestream lookups are external runtime services.
- Standalone app pages, JSON data and audio are served as ordinary same-origin project files under the chosen static host.
- Blogger itself supplies the theme runtime, blog feed and comment infrastructure.

These dependencies mean a successful local syntax check does not prove that third-party embeds, API quotas, CORS, referrer policy or Blogger template rendering will work in production.

## Runtime and publishing model

1. Blogger hosts the published blog/theme and the room page/embed workflow.
2. The repository contains the standalone HTML source documents and static data/media files.
3. Root `index.html` redirects to `pages/room.html`; the room loads sibling app pages and root-level data/assets using relative URLs.
4. The music player, wardrobe and UFO catcher exchange messages with the room host.
5. User-specific state is stored primarily in browser localStorage; it is not a cloud-synced account database.

Do not introduce GitHub Pages, a bundler, or a build pipeline as an assumed deployment target. Any future hosting/build change needs an explicit decision and a URL/MIME/CORS compatibility check.

## Data-generation flow

The JP archive has a two-stage generated-data pipeline:

1. `wsilt*.json` → `build-jp-song-catalog.py` → `jp-song-catalog.json` and `jp-song-unavailable.json`. The latter contains IDs for source entries without a title.
2. `jp-song-unavailable.json` + manually maintained `jp-song-unavailable-resolved.json` → `build-jp-song-unavailable.py` → `jp-song-unavailable-active.json`.

The music player reads `jp-song-catalog.json`, `jp-song-unavailable-active.json`, `jp-song-unavailable-resolved.json`, `uploader-romaji.json`, `albums.json`, `smule-catalog.json`, `spotifywrapped.json` and `JPtop100.json`. The room separately reads `livestream.json` and `utbep.json` for livestream detection and its fallback video playlist.

The repository-check workflow rebuilds the JP catalogue and checks both generated outputs (`jp-song-catalog.json` and `jp-song-unavailable.json`) for drift before rebuilding the active unavailable list. The inline-script checker strips HTML comments before locating script tags, avoiding false matches from the room source-map comment. The album workflow was also exercised end-to-end: the example directive was clarified, the real `Blue Weekend` exclusion was restored to `albums.txt`, the generated `albums.json` was rebuilt, and all workflows that push generated data now rebase before pushing to reduce concurrent-update failures.

## Known audit notes

- `data/playlists/livestream.json` contains a populated Google YouTube Data API key. Because the room uses it from browser code, it is publicly visible by design; verify in Google Cloud that it is restricted to the intended HTTP referrers and only the required API/quota. The repository cannot prove the cloud-side restrictions.

- The four local Smule audio files in `assets/audio/smule/` are currently **not wired into playback**. The music player and room contain a local-audio playback branch, but `generate_smule_catalog.py` does not copy `audioUrl` or `source` from its source/metadata, and `SMULE-METADATA.md` does not define those fields. The files therefore remain stored assets rather than active fallback tracks until the data contract and generator are deliberately extended.

- The album build workflow was not previously triggered by generator-only edits. Its path filter now includes the generator and workflow file. The `albums.txt` example exclusion line was also clarified as an example comment after the workflow exposed that the generator interpreted it as a real directive; regression coverage now lives in `tests/test_build_albums.py`.
- The repository-check workflow passed after the generated JP unavailable-ID file was synchronized to the builder's canonical compact output. The run verified Python tests, JP catalogue and unavailable-list drift checks, uploader-romaji drift checks, inline JavaScript syntax, active unavailable-list generation and JSON parsing.

- `README.md` was previously only a minimal title; this guide is the new repository entry point.
- `css/` currently has no stylesheet files, and the proposed extracted room modules are not present in the current tree.
- The room-specific documents are intentionally narrower than this repository guide.
- The stale UFO catcher BGM URL was corrected in `pages/ufo-catcher.html` in commit `399e470a3b6f3dec80c33790d7fb1749be67ea76`. The scanned main runtime and app HTML now use `5kGsKoasaU/DJ` for repository-hosted raw assets.
- This inventory was refreshed after the room moved to `pages/room.html` on 2026-12-13. Update it when folders, generators, datasets, app pages or deployment assumptions change.

## Documentation maintenance

When adding a file, update the relevant inventory section and identify:
- whether it is source, generated output, runtime asset, reference or archive;
- who consumes it;
- which generator or workflow owns it, if applicable;
- whether it is loaded at runtime or only used during development/testing.

For room-specific changes, update [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md) when a live dependency/lifecycle contract changes, and update [ROOM-MODULE-ARCHITECTURE.md](ROOM-MODULE-ARCHITECTURE.md) only when the proposed extraction boundaries or migration status change.
