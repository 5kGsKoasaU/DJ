# Repository guide

This is a map of the files and data that are maintained in this repository. For runtime and hosting decisions, see [HOSTING-INDEPENDENT-ARCHITECTURE.md](HOSTING-INDEPENDENT-ARCHITECTURE.md).

## Application

| Path | Purpose |
|---|---|
| `index.html` | Local entry point. |
| `pages/room.html` | Room, shared state, audio coordination, and mini-app host. |
| `pages/music-player.html` | Music library and player. |
| `pages/dress-up.html` | Wardrobe and NPC outfit selection. |
| `pages/ufo-catcher.html` | Arcade game and prize scrapbook. |
| `index-blogger.html` | Parked legacy Blogger wrapper. |

## Supporting files

- `assets/` — project-owned audio and media.
- `data/images/` — artwork, gifts, prizes, and oshi catalogues.
- `data/playlists/` — playlist sources and generated catalogues.
- `scripts/` — data-generation scripts.
- `tests/` — Python tests, including the local HTTP-delivery check.
- `.github/workflows/` — automated checks and catalogue-generation workflows.
- `references/` — historical source snapshots and archived cleanup notes; not the active room implementation.

## Data generation

Edit source inputs, then run the matching generator or workflow. Do not hand-edit generated outputs unless the file is explicitly maintained by hand.

| Source | Generated output |
|---|---|
| `albums.txt` | `albums.json` |
| `wsilt1.json`, `wsilt2.json` | `jp-song-catalog.json` |
| `jp-song-unavailable-resolved.json` | `jp-song-unavailable-active.json` |
| `smule.json`, `smule-metadata.json` | `smule-catalog.json` |

Other runtime data includes `livestream.json`, `utbep.json`, `spotifywrapped.json`, `JPtop100.json`, `artrepo.json`, `gft.json`, and `oshirepo.json`.

For the Smule-specific refresh and metadata format, see [SMULE-METADATA.md](../data/playlists/SMULE-METADATA.md).

## Important maintenance note

The repository checks validate scripts, generated data, JSON, and inline JavaScript syntax. The HTTP-delivery test checks that local pages and assets can be served. These checks do not replace browser testing of the room and its mini-apps.

The livestream data includes a YouTube Data API key delivered to the browser. It is public to visitors; manage its restrictions and quota in Google Cloud.
