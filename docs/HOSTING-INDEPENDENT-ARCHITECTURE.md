# DJ architecture

## Goal

Keep DJ as a browser-based static application that can run locally and on ordinary static hosting. No backend, paid hosting, framework rewrite, or desktop installer is required.

## Current design

- `index.html` is the standard local entry point and opens `pages/room.html`.
- `pages/room.html` is the standalone room and integration host.
- The music player, dress-up app, and UFO catcher are separate HTML pages. The room opens them in iframes; each can also be opened directly.
- `data/` and `assets/` contain the JSON and media used by the pages.
- `index-blogger.html` is a separate legacy wrapper and is parked for now.

The room is still one large HTML file with inline CSS and JavaScript. A module split is not implemented and is not a prerequisite for local operation.

## Decisions

- Keep the browser and static files as the normal runtime.
- Do not depend on GitHub Pages or any particular host.
- Keep Blogger-specific behaviour out of the standalone room.
- Keep `index.html` simple; do not add diagnostic controls or a second entry flow.
- Preserve existing room behaviour, app communication, and saved data when changing delivery or hosting.
- Do not silently mix local files with remote fallbacks. The room, music player, and UFO catcher load project JSON from their page-relative paths.

## Local use

Run this from the repository root:

```bash
python -m http.server 8000
```

Then open http://localhost:8000/. Do not use `file://`; browser security and embedded media behave differently.

## Verification

The automated checks include `tests/test_local_http_delivery.py`. It verifies that the entry and app pages are served, JSON files under `data/` parse when served, and audio files under `assets/audio/` are reachable and non-empty.

That is a delivery check, not a browser test. It does not establish that room interactions, iframe messaging, pet movement, responsive layout, saved-state behaviour, or audio playback work. Do not call those behaviours verified without exercising them in a browser.

YouTube embeds depend on browser referrer/origin behaviour. Browser storage is scoped to the site origin, so changing domains does not automatically transfer saved data.

## Working rule

Fix an observed runtime problem with the smallest safe change, then verify the affected behaviour. Update this document only when a decision or implementation changes. Avoid adding plans, checklists, or diagnostic features unless they solve a demonstrated need.
