# DJ architecture

**Purpose:** keep DJ usable as an ordinary browser-based static application, without making Blogger or a particular hosting provider part of the room's runtime.

## Current structure

| Path | Responsibility |
|---|---|
| `index.html` | Standard root entry; redirects to the room. |
| `pages/room.html` | Canonical standalone room and mini-app host. |
| `pages/music-player.html` | Music player mini-app. |
| `pages/dress-up.html` | Wardrobe mini-app. |
| `pages/ufo-catcher.html` | UFO catcher mini-app. |
| `data/`, `assets/` | Project data and media, referenced by the app. |
| `index-blogger.html` | Separate legacy Blogger wrapper; currently parked. |

The room and mini-apps are separate HTML documents. The room opens the mini-apps in iframes; each app also supports direct opening. Keep one implementation of each app rather than maintaining a Blogger-only copy of its behaviour.

The room itself is still a large HTML document with inline styles and JavaScript. Files such as `room-core.js`, `room-audio.js`, or `room-pets.js` do not currently exist. Splitting the room into modules is a separate refactor, not a requirement for hosting independence, and is not part of the current work.

## Decisions

- Use ordinary HTML, CSS, JavaScript, JSON, and static media.
- Keep the browser as the normal way to use DJ.
- Do not require paid hosting, a backend, a database, an account system, a framework rewrite, or a desktop installer.
- Do not assume GitHub Pages or any single hosting provider.
- Keep the standard root entry simple: it opens the room directly.
- Keep Blogger-specific behaviour in the separate wrapper; do not add Blogger assumptions to the standalone room.
- Preserve existing room behaviour, app integrations, and saved data while making hosting changes.
- Do not add diagnostic controls or a second production entry flow.

## Local-first behaviour

The standard local entry point is `index.html`, which redirects to `pages/room.html`. Project JSON and assets should load from the local repository using paths relative to the relevant page. The room, music player, and UFO catcher no longer retry missing project JSON from jsDelivr; a missing local file should fail visibly rather than silently mixing local and remote versions.

Run a local HTTP server from the repository root:

```bash
python -m http.server 8000
```

Then open http://localhost:8000/. Do not use `file://`; browser security and embedded media behaviour differ.

## Verification status

The automated local HTTP-delivery test is in `tests/test_local_http_delivery.py`. It checks that:

- the root entry and four application pages are served;
- JSON files under `data/` are reachable and parse;
- audio files under `assets/audio/` are reachable and non-empty.

The test passed in GitHub Actions for commit `00486809db84fb2c4e30f3a4515aafd8ba4e79b3` (24 tests in the HTTP test run). This is a static delivery check, not a browser test.

A real browser check is still needed for room startup, mini-app opening and closing, pet movement, responsive layout, saved-state behaviour, and audio playback. Those behaviours must not be described as verified until they have actually been exercised.

## Hosting and browser constraints

- Static hosting must serve the HTML, JSON, and media paths without rewriting their relative locations.
- YouTube embeds depend on browser referrer/origin behaviour; use HTTP during local testing.
- Browser storage is origin-scoped. A move to a different domain creates a separate storage area; saved room and app data will not automatically follow.
- External services such as YouTube and Google Fonts may remain dependencies, but the room's own pages, JSON, and media should be delivered by the chosen host.

## How to work on the project

Make the smallest runtime change that addresses an observed issue, then test that behaviour. Update these notes only when an architectural decision or actual implementation changes. Do not create another audit, checklist, or diagnostic layer to describe work that has not been done.
