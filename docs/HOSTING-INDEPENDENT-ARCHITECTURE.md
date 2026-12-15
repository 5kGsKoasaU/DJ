# DJ Hosting-Independent Migration Plan

**Status:** Active migration; the independent room and mini-apps have passed initial user-reported localhost smoke tests. Broader portability and acceptance checks remain.  
**Repository:** `5kGsKoasaU/DJ`  
**Last reviewed:** 2026-12-13

This document is the working checklist for making DJ portable. Update it as decisions are made and tasks are completed. Do not treat a planned file or feature as implemented until it exists on the default branch and has been tested.

## 1. Goal and terminology

The goal is a **hosting-independent, browser-first static web application**.

DJ should run from ordinary web files and browser APIs. Blogger, GitHub Pages, Cloudflare Pages, another static host, or a local static server should act only as a place that serves those files—not as part of the application's runtime logic.

This does not mean removing every external service. YouTube, Google Fonts, and other genuinely external services may remain optional dependencies. It means DJ's core room, navigation, data, and mini-apps must not depend on Blogger or on one particular file-hosting provider.

### Hard constraints

- No paid hosting, paid backend, subscription, or mandatory distribution service.
- No mandatory account system, database, server, or edge function.
- No framework rewrite or bundler introduced just to make the project portable.
- No mandatory Tauri/Electron desktop app. Browser use remains the normal experience.
- Keep the current Blogger version working as a fallback until the independent version passes the acceptance checks.
- Preserve existing room behaviour, app features, local data formats, and media behaviour. Portability work is not a redesign.
- Do not casually reset, rename, or overwrite user-created browser data.

Free hosting providers may change their limits or terms. The protection is that DJ can be moved between hosts without rewriting its application.

## 2. Current repository facts

The default branch currently contains:

| Existing path | Current role | Migration treatment |
|---|---|---|
| `pages/room.html` | Clean standalone room base and application source of truth | Keep host-independent; no Blogger theme/wrapper logic. |
| `index-blogger.html` | Blogger-specific, room-only wrapper | Keep it small: Blogger viewport CSS and one iframe that navigates directly to the canonical `pages/room.html` URL. Do not copy the room into `srcdoc`; the room and its nested apps must share the hosted origin. |
| `index.html` | Standard root entry | Redirect immediately to `pages/room.html`. |
| `references/ROOM.html` | Historical Blogger-compatible room source | Keep intact as a rollback/reference copy. |
| `references/MAIN.html` | Blogger theme/template source | Blogger-specific; not part of the portable app. |
| `references/ROOM_clean.html` | Cleaner historical/reference room copy | Compare when useful; do not assume it is newer or safer than the current source. |
| `pages/music-player.html` | Music library and player | Reuse the same page; make direct opening and room-hosted opening both work. |
| `pages/ufo-catcher.html` | UFO catcher and prize scrapbook | Reuse one implementation; support both embedded and direct operation. |
| `pages/dress-up.html` | Wardrobe/outfit editor | Reuse the same page; support both direct and room-hosted operation. |
| `data/` | JSON catalogues and source data | Keep data local to the project with stable relative paths. |
| `assets/` | Audio and other static assets | Keep assets local to the project with stable relative paths. |
| `scripts/`, `tests/`, `.github/workflows/` | Data generation and repository checks | Keep development/maintenance tooling separate from browser runtime. |

Root `index.html` exists as a minimal redirect to `pages/room.html`. `pages/room.html` is the standalone base: Blogger-specific CSS, wrapper selectors, DOM reparenting, and Blogger JSON fallbacks have been removed. `index-blogger.html` is a compact Blogger HTML wrapper modeled on `references/SWITCH1123-1817.html`. It contains one room iframe and navigates that iframe directly to the canonical jsDelivr-hosted `pages/room.html` URL. The room and its nested mini-app iframes therefore share the jsDelivr origin. The user has reported successful localhost smoke tests for the room and mini-apps; the recent separation itself still needs browser regression testing. No extracted room CSS/JS module set exists on the default branch. The room-module plan in `ROOM-MODULE-ARCHITECTURE.md` is a separate refactor; it is not a prerequisite for portability.

## 3. Target layout

This is the intended application layout, not a command to move existing files immediately:

```text
DJ/
├── index.html                  # Platform-independent application entrance
├── index-blogger.html          # Compact Blogger wrapper/switcher snippet (DAN/UFO iframe host)
├── pages/room.html                   # Independent room page
├── pages/
│   ├── music-player.html       # Existing mini-app, reused
│   ├── ufo-catcher.html        # Existing mini-app, reused
│   └── dress-up.html           # Existing mini-app, reused
├── assets/                     # Project-owned media
├── data/                       # Project-owned JSON data
├── css/                        # Shared CSS only when useful
├── scripts/                    # Build/maintenance scripts
├── tests/
├── docs/
└── references/
    ├── ROOM.html               # Blogger-compatible fallback/source
    ├── ROOM_clean.html         # Historical/reference copy
    └── MAIN.html               # Blogger theme/template
```

### Entry point

`index.html` is the platform-independent root entry point. It immediately redirects to `pages/room.html`; it is not a separate welcome screen or app menu. `pages/room.html` remains the actual room application page. This follows the normal static-site convention that the root URL opens `index.html`.

A Blogger-specific entry page is a separate integration concern, not the reason the standard root `index.html` exists. `index-blogger.html` is a compact Blogger HTML snippet modeled on `references/SWITCH1123-1817.html`, not a second room implementation. It contains a single iframe that navigates directly to the canonical jsDelivr-hosted room page. Do not use `srcdoc` for this integration: `srcdoc` inherits Blogger's origin even when a `<base>` points to jsDelivr, separating the room's storage origin from its nested apps. Keep application logic in `pages/room.html` and the mini-app pages; do not copy that logic into the Blogger wrapper.

The standard static-host/local root uses `index.html` and redirects to `pages/room.html`. The existing Blogger deployment remains a separate integration and fallback; it does not need to use the standard root entry point. Do not rely on hostname auto-detection. Keep the shared application unaware of which entry point launched it.

Do **not** copy diagnostic/testing buttons from historical switcher or prototype files into the production landing page. Those controls were development utilities, not desired user-facing navigation. Use the old file only as a reference for any useful layout or navigation behaviour; do not treat its test controls or implementation as requirements. The standard root entry is intentionally a direct redirect into the room; no welcome screen or extra navigation step.

### Independent room

`pages/room.html` is the standalone base. It owns its own full-viewport stage and must render without Blogger's theme, widgets, page wrappers, or parent-page layout assumptions. Blogger-specific viewport overrides and wrapper selectors belong only in `index-blogger.html`; it hosts the standalone page inside an iframe rather than relocating the room DOM. The mini-app pages still have their own raw-GitHub JSON fallbacks; those are separate remaining portability work. The original `references/ROOM.html` remains untouched as the historical fallback/source.

### Mini-apps

Keep the existing three pages in `pages/`. Each page must detect whether it is running inside the room or as a top-level page and behave appropriately in either context. Shared features must not be duplicated into the room.

## 4. Decisions already made

| Topic | Decision |
|---|---|
| Application type | Ordinary static web application: HTML, CSS, JavaScript, JSON, images and audio. |
| Primary experience | Browser-first; no installation required. |
| Blogger | Keep as a working fallback/reference during migration. It is not the architecture the independent app should depend on. |
| GitHub | Source repository, not automatically the production host. |
| Hosting | Any compatible static host or local static server; free hosting is optional, not a dependency. |
| Entry points | Root `index.html` immediately redirects to the clean `pages/room.html` base. `index-blogger.html` is the separate Blogger-specific wrapper snippet; it loads the current standalone pages and does not duplicate room logic. |
| Blogger integration | Explicit Blogger-specific entry markup/presentation because the existing Blogger theme and page limitations require adjustments; no hostname auto-detection. |
| Navigation | The standard root opens `pages/room.html` directly. Existing Blogger navigation must reach the same room/app implementation with Blogger-valid URLs; no diagnostic/testing controls. |
| UFO catcher | One implementation; embedded and standalone modes. |
| Music player and dress-up | Same principle: one implementation, direct and room-hosted modes. |
| Room modules | Keep the separate gradual module-extraction plan. Do not combine a large room rewrite with the first portability milestone. |
| Saved data | Preserve keys and formats where possible; plan export/import because a new domain has a separate browser storage origin. |
| Document Picture-in-Picture | Optional later experiment, not required for the portable app. |
| Tauri / desktop packaging | Deferred; not part of the first migration. |

## 5. Work plan and completion gates

Work in order. A later phase should not conceal an unresolved dependency from an earlier phase.

### Phase 0 — Establish the baseline

- [x] Record the exact current default-branch commit used as the migration baseline: `5e8be6ba82c28223ecac6fc742b150cddcdbd1bd` (immediately before the independent-copy commit).
- [x] Record `references/ROOM.html` as the historical Blogger source used for the independent copy; reviewed baseline blob SHA: `ee1e6db998a5bf660e9a1f545299787b9bbde676`. `pages/room.html` is now the standalone application source of truth.
- [x] Record known room regressions/quirks and current mini-app behaviour (see **Known behaviour and regression notes — 2026-12-15** below).
- [x] Identify a rollback point before creating the independent copy: baseline commit `5e8be6ba82c28223ecac6fc742b150cddcdbd1bd`.
- [x] Keep this document and the repository guide aligned with actual implementation status (README and repository guide corrected on 2026-12-15; see note below).

#### Known behaviour and regression notes — 2026-12-15

This records previously observed behaviour and user-reported smoke-test results. It is not a claim that every interaction has passed a fresh regression suite.

**Room behaviour and known quirks**

- The standalone room is intended to preserve the existing room state, furniture, camera, NPCs/pets, Build Mode, audio, and mini-app launch behaviour. The independent-copy work is a host-separation change, not a room redesign.
- Historical room regressions from earlier cleanup work included clock flicker when toggling the lamp, a changed lamp-glow overlay, fullscreen/layout and camera-control regressions, UFO catcher/boombox breakage, and lost coffee dialogue. These are recorded as regression watch-items; their presence in the current pages/room.html baseline has not been established by this note.
- Audio ownership/arbitration is a sensitive shared behaviour: room background music must not overlap active media, and switching between room media sources must not leave stale playback. A dedicated local interaction check remains necessary.
- The current room, music-player, and UFO-catcher JSON loaders still contain jsDelivr @main fallbacks after their relative requests. Their presence is a known portability quirk, not evidence that local relative requests fail.

**Mini-app behaviour — user-reported localhost smoke tests**

- The user previously reported successful local HTTP smoke tests for the room and all three mini-apps, both embedded in the room and opened directly.
- Music player: direct and room-embedded opening reported successful. Its room integration includes readiness/state messaging and room-owned playback coordination; direct mode must remain usable without a parent room.
- UFO catcher: direct and room-embedded opening reported successful. Its prize album is shared with the room through the existing storage/message integration; standalone game and scrapbook behaviour still need explicit regression coverage.
- Dress-up: direct and room-embedded opening reported successful. Embedded outfit updates are sent back to the room; standalone operation should not require a parent.
- These are user-reported smoke-test outcomes, not a recorded exhaustive test matrix. Shared audio switching, save/progress persistence and synchronization, close/reopen lifecycle, and root-entry redirect remain separate checks.

#### Documentation alignment — 2026-12-15

Updated `docs/REPOSITORY-GUIDE.md` and the root `README.md` to match the current `index-blogger.html` implementation. The Blogger entry is room-only: it fetches `pages/room.html` from jsDelivr and mounts it with `srcdoc`; it also patches the room's three mini-app launchers to fetch and mount app HTML. The old guide incorrectly described a DAN/UFO switcher, a direct room/UFO choice, and local/GitHub source controls. The repository guide now also records that the room, music-player, and UFO-catcher JSON loaders retain jsDelivr `@main` fallbacks after relative requests.

Documentation commits:
- `docs/REPOSITORY-GUIDE.md`: `65deadfd204d3dc25c30a4f8a51552d1cf2ed3a6`
- `README.md`: `2474c89c9af641f35c990a4eecae1c06926b8ce7`

**Exit gate:** We can identify exactly which source version is being ported and how to roll back.

### Phase 1 — Audit portability dependencies (in progress)

**Implementation update — local JSON loading — 2026-12-15**

The room, music player, and UFO catcher now request project JSON only through their document-relative/local paths. Their automatic jsDelivr `@main` retries were removed so a missing local file produces a visible request failure instead of silently loading the current public branch. The Blogger wrapper remains a separate hosted entry point; it was not changed. This is the first runtime change in the local-first pass. Browser verification of every JSON request is still required.

Audit before changing runtime code. Inspect the room and all three mini-apps.

- [x] Find every internal `https://raw.githubusercontent.com/...` and `github.com/.../raw/...` reference (current-source scan of all four `pages/` runtime documents found zero matches; reviewed blobs are listed below).
- [x] Find every absolute Blogger URL, Blogger-specific DOM selector, widget/feed/comment dependency, template expression, and assumption about the parent page (current runtime-page scan findings recorded below; remaining Blogger-specific URL handling is classified, not removed).
- [x] Find every relative URL and determine which document it resolves against (current runtime references and base-document rules recorded below).
- [x] Find all CSS `url(...)`, JavaScript `fetch()`, image/audio/video sources, iframe sources, font imports, and dynamically constructed URLs (source-level inventory recorded below; runtime delivery remains unverified).
- [x] Inventory every `postMessage` message name, payload, sender/receiver, and origin check between room and mini-apps.
- [ ] Inventory iframe creation, load/ready handshakes, open/close/unload behaviour, and media ownership.
- [ ] Inventory localStorage/sessionStorage/IndexedDB keys, data shapes, and which page owns each key.
- [ ] Identify browser features and external services that are optional versus essential.
- [ ] Classify each finding as: Blogger-coupled, GitHub-host-coupled, external-service dependency, portable already, or unknown/needs test.

**Audit output:** Add a concise dependency table to this document or a linked audit file. Include file, exact code location/identifier, current behaviour, portability risk, proposed treatment, and verification method. Do not replace URLs until their intended path and base are understood.

#### Room and mini-app postMessage contracts — 2026-12-15

Reviewed the current postMessage() calls and message event listeners in the four runtime documents. This table records the application protocol identified by the djRoom discriminator. Payload fields below are the fields read or written by the current code; optional arrays are not guaranteed to have equal lengths unless the sender constructs them that way.

| Direction | Message name (djRoom) | Payload | Sender → receiver / behaviour |
|---|---|---|---|
| Room → music player | musicRoomState | status string; playing boolean; hasQueue boolean; index number; queue, songIds, titles, uploaders, sources, smuleUrls arrays; vinyl string. | Room sends current record-player state through setRoomMusicStatus(). Music player updates its now-playing bar and recent-list state. |
| Room → music player | musicRefreshLikes | id string (current track identifier). | Room sends after changing Likes from the record-player bar; music player reloads its library and rerenders Likes when that view is active. |
| Room → music player | musicOpenUploader | uploader string. | Room sends after the music player reports ready, or immediately if it is already ready; music player switches to the selected uploader's archive channel. |
| Music player → room | musicReady | No additional fields. | Music player sends after installing its message listener and starting its initial render/load calls. Room clears its readiness timeout, marks the overlay ready, sends current room state, and flushes any pending uploader request. |
| Music player → room | musicPlay | queue array of video IDs; songIds, titles, uploaders, sources, smuleUrls, audioUrls, audioImages, startSeconds, endSeconds arrays; vinyl string; startIndex number; allowUploaderBrowse boolean; mode string (currently sequential). | Music player sends a selected collection/queue. Room validates queue IDs, replaces the active room music session, and starts playback using the room-owned player/audio path. |
| Music player → room | musicLikeState | id string; liked boolean. | Music player can report a Like state. Room updates the record-player Like control only when the ID matches the current track. |
| Room receiver only | musicStop, musicPrevious, musicNext, musicToggle, closeMusicPlayer | No payload fields read. | Room has receiver branches for these commands, but a full current-source scan of pages/music-player.html found no sender for them. Treat as currently unused/legacy-compatible receiver cases, not as confirmed active flows. |
| Room → dress-up | dressUpState | outfit string. | Room sends its saved outfit after receiving dressUpReady; dress-up applies it without echoing an update back. |
| Dress-up → room | dressUpReady | outfit string (current outfit ID). | Dress-up sends after installing its message listener and rendering. Room marks the overlay ready and sends the saved room outfit. |
| Dress-up → room | dressUpApplyOutfit | outfit string (outfit ID). | Dress-up sends when the user selects an outfit; room checks the ID against OUTFITS, updates the room state, applies the outfit and saves. |
| Dress-up → room | closeDressUp | No additional fields. | Dress-up sends on Escape; room closes the app window. |
| Room → UFO catcher | roomPrizeAlbumSync | prizes array of prize objects. | Room sends the saved collection after ufoReady; UFO catcher validates entries against its loaded master prize catalogue, merges by prize URL and saves. |
| Room → UFO catcher | roomOpenScrapbook | No additional fields. | Room sends after readiness when opened in scrapbook-only mode; UFO catcher opens the scrapbook overlay. |
| UFO catcher → room | ufoReady | catalogOk boolean; catalogCount number. | UFO catcher sends after its message listener and game initialization are in place. Room clears its readiness timeout, marks the overlay ready, warns if the catalogue is empty, and sends the saved prize album. |
| UFO catcher → room | prizeAlbumUpdated | prizes array of prize objects. | UFO catcher sends after saving its unlocked prizes. Room filters against its own prize catalogue, removes duplicate URLs, caches the sanitized collection and writes the shared room storage key. |
| UFO catcher → room | closeUfo | No additional fields. | UFO catcher sends when the user requests exit/close while embedded; room closes the game window. |

**Origin and source checks**

- All three mini-app receivers check event.source === parent (or window.parent) before processing room messages. They do not check event.origin.
- The room's music, dress-up and UFO receivers compare event.source with the corresponding iframe's contentWindow. They do not check event.origin.
- App-protocol senders use '*' as the target origin. This works with the current same-origin local layout, but does not pin delivery to the expected origin.
- The room's YouTube TV controls also call postMessage(), but those are third-party YouTube IFrame API commands: JSON strings with event: 'command', func values such as setVolume, mute/unMute, and playVideo, targeted to https://www.youtube.com. They are not part of the djRoom room/mini-app contract.
- No separate app-protocol message listener was found in the other pages. The source scan found one application message listener in each mini-app and three room listeners (music, dress-up and UFO).

**Readiness ordering**

- Music player and dress-up install their message listeners before sending their respective musicReady / dressUpReady messages.
- UFO catcher installs its message listener before sending ufoReady at the end of initialization.
- The room registers its corresponding message listeners as part of room startup, before a user can open the app iframe. Its ready handlers send initial state only after the child announces readiness.
- This is a source-order review, not a timing test in a browser.

**Portability/security treatment**

The message protocol itself is independent of Blogger and uses ordinary browser postMessage. For a hosting-independent hardening pass, consider replacing wildcard target origins with the expected same-origin value and adding explicit event.origin checks alongside the existing event.source checks. Do this only after confirming the supported hosting origins and any intentionally cross-origin deployment model. Keep the djRoom message names and payload shapes stable during the hosting migration unless a separately tested protocol change is approved.

**Result:** current app message names, observed payload fields, senders, receivers, readiness order, and source/origin checks are inventoried. The music player's five room-receiver command branches without current senders are explicitly marked as unused/legacy-compatible. This completes the source-level message-contract audit only; no runtime messaging code was changed and no browser timing/security test was performed.

#### CSS, fetch, media, iframe, font and constructed-URL inventory — 2026-12-15

Source-level review of the current four `pages/` runtime documents. Line numbers below refer to the current blobs listed in the repository guide and should be refreshed if those files change.

| File / location | Resource or construction | Current behaviour | Portability treatment / verification |
|---|---|---|---|
| `pages/room.html:32-33`; `pages/music-player.html:8`; `pages/ufo-catcher.html:8-10`; `pages/dress-up.html:8` | Google Fonts CSS (`fonts.googleapis.com`, `fonts.gstatic.com`) | Loads Press Start 2P and, in the room, Noto Sans JP and Noto Sans Symbols 2. | External optional presentation dependency; verify font requests and fallback rendering on the target host. No local `@import` or `@font-face` file URLs found. |
| `pages/room.html:1984-2000`, `pages/music-player.html:2120-2137`, `pages/ufo-catcher.html:1896-1914` | JSON `fetch()` helpers | Each tries a document-relative project path first, then a jsDelivr `@main` URL derived from the path. | Local/static mode should succeed on the first request. CDN fallback is GitHub-host-coupled and can mask a broken local path; test local requests independently. |
| `pages/room.html:8493-8535` | YouTube Data API `channels` and `search` endpoints | Fetches channel/live search metadata using the configured API key. | External service; verify API key restrictions, quota, referrer behaviour and graceful failure. |
| `pages/room.html:4940`, `pages/room.html:8638`, `pages/room.html:8772`; `pages/music-player.html:1886`, `1937`, `2701`; `pages/ufo-catcher.html:3258`, `3484`, `3791-3818` | YouTube IFrame API, watch/playlist URLs, embed URLs and `i.ytimg.com` thumbnails | Room and music player use YouTube playback/queue URLs; UFO catcher uses YouTube thumbnails and a `youtube-nocookie.com` embed for video details. | External service dependency; verify playback, thumbnail fallback, referrer/embedding policy and local-vs-hosted behaviour. |
| `pages/room.html:8665`, `pages/room.html:8690-8812` | Twitch embed script and dynamically generated player iframe document | Loads Twitch's embed library, constructs the player with the required ancestor `parent` host list, and assigns generated player markup to an iframe `src`. | External service; verify secure origin, all ancestor hosts, iframe lifecycle and graceful failure. |
| `pages/room.html:8274`, `pages/room.html:9555` | StreamAudio OPM radio stream | Radio stream URL is assigned to an audio element at runtime. | External audio service; verify availability, CORS/media behaviour and stop/switch arbitration. |
| `pages/music-player.html:2301-2302`, `2326-2327` | TheAudioDB artist and album artwork lookup endpoints | Fetches optional artwork metadata; results are cached in localStorage. | External optional enrichment; app should continue if unavailable. Verify network failure fallback. |
| `pages/room.html:1617`, `2703`, `8209`, `pages/ufo-catcher.html:1680-1681`, `pages/music-player.html:2046-2050` | Local audio sources | Room BGM track list and ukulele audio; UFO catcher BGM `<audio><source>`; dynamically constructed Smule local fallback path. | Project-owned assets; verify HTTP status/MIME and actual browser decoding/playback. |
| `pages/room.html:4112`, `5336`, `5454` | Dynamically created iframe `src` values | Room opens the sibling UFO catcher, music player and dress-up pages. | Relative to `pages/room.html`; target files resolve as sibling pages. Verify ready/timeout/close lifecycle in browser. |
| `pages/room.html:5062`, `8069`, `8138`, `8154`, `9240`; `pages/ufo-catcher.html:3894-3897` | Dynamic image `src` values | Room artwork/standee images come from catalogue or user-provided URLs; UFO prize images come from `gft.json` and may be upgraded from `/s1600/` to `/s0/` for lightbox display. | Primarily external/data-driven image hosts; verify allowed URL schemes, image fallback and the remaining Blogger URL-size convention. |
| `pages/ufo-catcher.html:3791-3797` | YouTube thumbnail URL construction | Builds thumbnail URLs from video ID and quality variants. | External; verify quality fallback when images are missing. |

**CSS result:** no external CSS `url(...)` assets or `@import` rules were found in the four runtime documents. The room contains one `url(#oshi-standee-hard-outline)` SVG fragment reference; it refers to an inline SVG filter, not a network resource. SVG namespace URLs (`http://www.w3.org/2000/svg` and `http://www.w3.org/1999/xlink`) are markup namespaces, not fetches.

**Other dynamic URL notes:**
- Room art and standee URLs are loaded from `artrepo.json` and `oshirepo.json`; prize image URLs are loaded from `gft.json`. User-added art/standee URLs are user-provided and stored in browser storage. These values are not hardcoded project-relative paths.
- Music-player catalogue data requests use the shared `RAW='../data/playlists/'` prefix and request `smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`, `jp-song-unavailable-active.json`, and `jp-song-catalog.json`.
- The current four pages contain no HTML `<iframe>` source attributes in static markup; the room creates its app/media iframes in JavaScript. The UFO catcher has a static audio/source element. The dress-up page has no fetch, media, or project-relative asset request in this scan.

**Result:** source locations and categories for the requested URL/resource classes are recorded. This completes the source-inventory checklist item only; it does not verify remote service availability, local HTTP status/MIME, CORS, browser media decoding, or actual iframe behaviour. No runtime code was changed.

#### Current relative URL inventory and base-document resolution — 2026-12-15

Reviewed the current runtime HTML files and the two entry documents. Relative references are resolved against the requesting document's `document.baseURI` (normally its own page URL). They are not resolved against the page that opened an iframe.

| Requesting document | Relative URL / construction | Resource | Resolution under the normal local layout |
|---|---|---|---|
| `index.html` (repository root) | `pages/room.html` | Canonical room entry | `<repo>/pages/room.html` |
| `pages/room.html` | `ufo-catcher.html`, `music-player.html`, `dress-up.html` | Three sibling app iframe documents | `<repo>/pages/<app>.html` |
| `pages/room.html` | `../data/images/gft.json`, `../data/images/artrepo.json`, `../data/images/oshirepo.json` | Room prize, art and standee catalogues | `<repo>/data/images/...` |
| `pages/room.html` | `../data/playlists/jp-song-catalog.json`, `../data/playlists/livestream.json`, `../data/playlists/utbep.json` | Room music catalogue, livestream data and TV fallback playlist | `<repo>/data/playlists/...` |
| `pages/room.html` | `../assets/audio/bgm/gymnopedieno1satie8bitclassics.m4a`, `../assets/audio/ukulele/uk1.m4a` | Room BGM and ukulele audio | `<repo>/assets/audio/...` |
| `pages/music-player.html` | `../data/playlists/` + JSON filename | `smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`, `jp-song-unavailable-active.json`, `jp-song-catalog.json` | `<repo>/data/playlists/<filename>` |
| `pages/music-player.html` | `../assets/audio/smule/` + `encodeURIComponent(filename)` | Local Smule audio fallback files | `<repo>/assets/audio/smule/<encoded filename>` |
| `pages/ufo-catcher.html` | `../data/images/gft.json` | Prize catalogue | `<repo>/data/images/gft.json` |
| `pages/ufo-catcher.html` | `../assets/audio/bgm/nocturneop9no2chopin8bitclassics%20.m4a` | UFO catcher BGM; `%20` represents the literal space in the filename | `<repo>/assets/audio/bgm/...` |
| `pages/dress-up.html` | No project-relative resource URL found | Self-contained app page | No additional local resource request identified |

**Base-document rules and caveats**

- In the standalone local/static layout, each app document lives under `pages/`, so its `../data/` and `../assets/` paths correctly resolve to repository-root folders. The room's sibling app URLs correctly resolve inside `pages/`.
- The Blogger wrapper deliberately injects a jsDelivr `<base>` for the room and rewrites `../assets/` and `../data/` references to CDN-root URLs before assigning `srcdoc`. That is a separate Blogger-specific base-URL treatment; it is not the local/static resolution model.
- The room and UFO catcher JSON loaders first request their relative paths and then try a jsDelivr `@main` fallback. The music player does the same for its `../data/playlists/` and generated local-audio paths. The fallback path is derived by stripping leading `../` segments and appending the remainder to the CDN repository root.
- Catalogue-provided artwork/prize images, YouTube thumbnails/embeds, radio streams, Twitch embeds and user-added artwork URLs are data-driven or external absolute URLs, not project-relative references. They are covered by the URL/service audit, not this relative-path table.
- `about:blank`, `/watch`, `/hqdefault.jpg`, `/s0`, `/s96/`, `/data/`, and SVG fragment references such as `url(#oshi-standee-hard-outline)` are not project-relative file paths. They are internal document/provider URL fragments or path components used when constructing external URLs.
- No CSS `url(...)` file asset or `@import` font path was found in the four runtime pages. The room's one CSS `url(#...)` occurrence is an inline SVG fragment reference, not an external asset.

**Result:** every project-owned relative resource reference identified in the current runtime pages is anchored from its own page under `pages/` and maps to an existing repository-root data/assets path or sibling app page. This is a source-level path/base audit only; actual HTTP delivery, subpath hosting, status codes, MIME types and media decoding remain unverified. No runtime code was changed.

#### Blogger coupling and parent-page assumptions — 2026-12-15

Scanned all four current `pages/` runtime documents for absolute Blogspot/Blogger URLs, Blogger template syntax, Blogger DOM selectors, feed/comment/widget integration, and parent-window assumptions.

- No absolute `blogspot`/`blogger` URLs, Blogger template expressions (`b:`/`data:`/`expr:`), Blogger DOM selectors, or blog feed/comment/widget integrations were found in the four runtime pages.
- `pages/room.html` still has two Blogger-named comments: the JSON-loader comment around line 1982 explains the Blogger wrapper's injected jsDelivr base URL; the playback comment around line 4641 describes a YouTube playback workaround as Blogger-specific. These comments should be checked/rewritten during a later focused code-comment cleanup; they are not Blogger DOM or template dependencies themselves.
- `pages/ufo-catcher.html` around line 3887 rewrites Blogger-hosted image URL size segments from `/s1600/` to `/s0/` for the lightbox, with fallback to the original URL. This is an active Blogger image-URL convention dependency in the prize-image path. The actual image URLs are data-driven from `gft.json`; retain this as a known compatibility treatment until the catalogue's image hosts and desired full-size behaviour are deliberately reviewed.
- The mini-apps use `window.parent` only for guarded room integration: music-player readiness/state and playback messages; UFO prize-album sync, readiness, scrapbook and close messages; dress-up readiness, outfit sync and close messages. Their code checks whether a parent exists before sending and checks `event.source` when receiving. This is an intentional embedded-mode contract, not a requirement that a room parent exist for standalone opening.
- `pages/room.html` has no `window.parent`, `parent.document`, `parent.location`, `window.top`, or `document.referrer` dependency in this scan. Its `location.ancestorOrigins` use around line 4573 builds the `parent` hostname list required by the Twitch embed API; that `parent` parameter is a provider requirement, not access to a parent-page DOM.

**Classification:** no Blogger template/wrapper coupling remains in the standalone runtime structure, but the UFO prize lightbox still understands Blogger image URL conventions. The Blogger wrapper itself remains intentionally Blogger-specific and is outside this four-page runtime scan.

#### Internal raw-GitHub URL scan — 2026-12-15

Scanned the complete current contents of all four runtime documents for absolute `raw.githubusercontent.com` URLs and `github.com/.../raw/...` URLs:

| File | Blob SHA reviewed | Matching references |
|---|---|---:|
| `pages/room.html` | `95cb5092142d586676925773afa53e979d58b891` | 0 |
| `pages/music-player.html` | `5befe6720e7b967b0bad71f0c8c8bf2fe38b35a7` | 0 |
| `pages/ufo-catcher.html` | `4f285661a80900964bc949acbcebe2cbc67f841f` | 0 |
| `pages/dress-up.html` | `b3bd1404d7403e011938c71d7cd4c75d9c927903` | 0 |

**Result:** no internal raw-GitHub URL references remain in the four current runtime pages. This does not mean the repository has no GitHub/CDN coupling: the Blogger wrapper intentionally fetches from jsDelivr, and three JSON loaders retain jsDelivr fallbacks. Those are tracked separately.

#### Preliminary scan — 2026-12-13 (not a complete audit)

A first source scan of the current room and three app pages found:

| File | Initial finding | Portability implication |
|---|---|---|
| `references/ROOM.html` | Contains 12 hardcoded raw-GitHub URL references, including the music-player and dress-up HTML, UFO-catcher HTML, JSON catalogues and audio. The room fetches some app HTML and mounts it through an iframe `srcdoc` flow. | The room currently treats GitHub's raw-content service as part of its runtime. Convert project-owned resources to app-relative URLs only after tracing how fetched HTML is rewritten/mounted and how its nested resources resolve. |
| `pages/music-player.html` | Contains 2 hardcoded raw-GitHub references: its playlist/catalogue base and the local Smule audio fallback URL. It sends room messages only when `parent !== window`. | Direct opening has a basic no-parent guard, but data/audio loading remains GitHub-host-coupled. Check nested-page path handling and whether every room handshake has a timeout/fallback. |
| `pages/ufo-catcher.html` | Contains 2 hardcoded raw-GitHub references: its prize catalogue and UFO BGM asset. It guards parent messaging and has a standalone navigation path. | Its direct mode is partly anticipated already; project data and audio still depend on raw GitHub URLs. Verify game boot and scrapbook behaviour without a parent. |
| `pages/dress-up.html` | No raw-GitHub URL or browser-storage call found in the initial scan. It sends readiness/outfit messages only when embedded. | It appears simplest to open directly, but its asset references and standalone UX still need a full check. |

The initial scan also found `postMessage` use in all four runtime documents and localStorage use in the room, music player, and UFO catcher. This is only a first-pass count, not a complete message-contract or storage-key inventory. Exact message names/payloads, all storage keys/schemas, dynamic URL construction, CSS URLs, and third-party service dependencies remain to be documented.

**Detailed dependency inventory — 2026-12-13 (source review pass 2; historical baseline)**

The following is a source-level inventory from the current default-branch files. Line numbers refer to the versions listed here and will need refreshing after edits:

| File | Blob SHA reviewed |
|---|---|
| `references/ROOM.html` | `ee1e6db998a5bf660e9a1f545299787b9bbde676` |
| `pages/music-player.html` | `f731407cb1109505521147addfc2930830167e0f` |
| `pages/ufo-catcher.html` | `c9adffbbe8eb23add8e3b0be37c147d25bfc13cf` |
| `pages/dress-up.html` | `b3bd1404d7403e011938c71d7cd4c75d9c927903` |
| `references/MAIN.html` | `8bb5fd2f5fdb30987938b30a5cd8caf09edd6d3a` |

#### A. Project-owned runtime URLs

These were the raw-GitHub references in the reviewed baseline files. This table is a historical inventory of what was found before the first portability edits; the current state is recorded in source review pass 3 below.

| Current source | Location | Resource | Treatment |
|---|---:|---|---|
| Room | 1701 | `assets/audio/bgm/gymnopedieno1satie8bitclassics.m4a` | Relative project asset |
| Room | 4084 | `pages/dress-up.html` | Prefer direct same-origin iframe URL rather than fetching HTML into `srcdoc` |
| Room | 4092 | `data/images/gft.json` | Relative project data; shared with UFO game |
| Room | 4095 | `pages/ufo-catcher.html` | Prefer direct same-origin iframe URL rather than fetching HTML into `srcdoc` |
| Room | 4282 | `pages/music-player.html` | Prefer direct same-origin iframe URL rather than fetching HTML into `srcdoc` |
| Room | 4283 | `data/playlists/jp-song-catalog.json` | Relative project data |
| Room | 8233 | `data/images/artrepo.json` | Relative project data |
| Room | 8359, 8408 | `assets/audio/ukulele/uk1.m4a` | Relative project asset; same URL appears in initial source and error fallback |
| Room | 8599 | `data/images/oshirepo.json` | Relative project data |
| Room | 8608 | `data/playlists/livestream.json` | Relative project data |
| Room | 8925 | `data/playlists/utbep.json` | Relative project data |
| Music player | 1691 | `data/playlists/` base URL | Replace with a path resolved from the app document, not a hardcoded host |
| Music player | 2046 | `assets/audio/smule/` plus mapped filenames | Relative project asset path |
| UFO catcher | 1681 | `assets/audio/bgm/nocturneop9no2chopin8bitclassics .m4a` | Relative project asset; preserve the existing encoded space in the filename |
| UFO catcher | 1895 | `data/images/gft.json` | Relative project data; same catalogue used by room |

The music player's playlist base currently loads these JSON files: `smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`, `jp-song-unavailable-active.json`, and `jp-song-catalog.json`.

Other URLs are genuine external integrations rather than project-host dependencies: Google Fonts; YouTube watch/embed/thumbnail/iframe API; YouTube no-cookie embeds; Twitch player; Open-Meteo weather API; YouTube Data API v3; TheAudioDB artist/album artwork lookup; StreamAudio radio stream; user-supplied image URLs; and the image URLs stored in project JSON catalogues. Keep these classified separately. Some may fail due to API keys, browser restrictions, ad blockers, embed permissions, or provider policy even when DJ is hosted correctly.

#### B. Room ↔ mini-app message contracts

The room checks `event.source` against the specific iframe's `contentWindow` before handling messages. Mini-apps check that the sender is `window.parent`. Messages currently use target origin `*`; the source-window checks are the actual sender filter. Once all pages are served from the same origin, consider using an explicit origin where practical, but preserve the message names and payloads during the first port.

| Direction | Message | Payload / effect |
|---|---|---|
| Music player → room | `musicReady` | No required payload; readiness handshake |
| Room → music player | `musicGetLikeState` | `id`; request current liked state |
| Music player → room | `musicLikeState` | `id`, `liked` |
| Room → music player | `musicToggleLike` | `id`, `title`, `uploader` |
| Room → music player | `musicRefreshLikes` | No required payload; reload app library |
| Room → music player | `musicOpenUploader` | `uploader` |
| Room → music player | `musicRoomState` | Playback state: `playing`, `queue`, `index`, `status`, `hasQueue`, `titles`, `uploaders`, `sources`, `songIds` |
| Music player → room | `musicPlay` | `vinyl`, `queue`, `songIds`, `titles`, `uploaders`, `sources`, `smuleUrls`, `audioUrls`, `audioImages`, `startSeconds`, `endSeconds`, `startIndex`, `allowUploaderBrowse`, `mode` (currently `sequential`); room handler passes the complete message to `startRoomMusicPlayback(data)` |
| Music player → room | `musicStop`, `musicPrevious`, `musicNext`, `musicToggle` | No additional payload required |
| Music player → room | `closeMusicPlayer` | Close the room app window |
| Dress-up → room | `dressUpReady` | `outfit` |
| Room → dress-up | `dressUpState` | `outfit` |
| Dress-up → room | `dressUpApplyOutfit` | `outfit` |
| Dress-up → room | `closeDressUp` | Close the room app window |
| UFO catcher → room | `ufoReady` | `catalogOk`, `catalogCount` |
| Room → UFO catcher | `roomPrizeAlbumSync` | `prizes` array |
| Room → UFO catcher | `roomOpenScrapbook` | No additional payload; opens scrapbook-only mode |
| UFO catcher → room | `prizeAlbumUpdated` | `prizes` array |
| UFO catcher → room | `closeUfo` | Close the room app window |

YouTube iframe API messages (JSON strings such as `command/setVolume` and `command/playVideo`) are a separate provider protocol, not part of the DJ mini-app message contract.

#### C. Browser storage inventory

The room and UFO game intentionally share the prize-album key. The music player owns a separate library key family. Keep every key and its serialized shape stable during migration; a domain change will still create a separate browser-storage origin and therefore requires export/import or an explicit migration path.

| Owner | Key | Stored value / role |
|---|---|---|
| Room | `danjoshiRoom.v1` | Main room state JSON; includes room state, audio preferences and `layoutVersion: 2` |
| Room | `danjoshiRoom.v1.deskNotes` | Plain-text desk notes |
| Room | `danjoshiRoom.v1.deskTasks` | JSON array of task objects; accepted entries have string `text`, capped at 100 |
| Room | `danjoshiRoom.v1.buildPresets` | JSON array of named room presets, including room state and selected local data |
| Room | `danjoshiRoom.v1.posterDesigns.v1` | JSON poster-design data |
| Room | `danjoshiRoom.v1.artFrameUrl` | Selected artwork URL |
| Room | `danjoshiRoom.v1.artPersonalUrls` | JSON array of user-added artwork URLs, capped at 100 |
| Room | `danjoshiRoom.v1.oshiStandeeUrls` | JSON array of standee URL slots |
| Room | `danjoshiRoom.v1.oshiPersonalUrls` | JSON array of user-added standee URLs, capped at 100 |
| Room | `danjoshiRoom.v1.mediaVolumes.v1` | JSON object currently saved as `{ shared: number }` |
| Room | `danjoshiRoom.v1.mediaMuted.v1` | String boolean |
| Room | `danjoshiRoom.v1.audioNormalization.v1` | One-time migration marker; string `done` |
| Room | `danjoshiRoom.v1.hourlyChime` | String boolean |
| Room | `danjoshiRoom.v1.mealCheckins` | JSON object keyed by local-day/meal check-in |
| Room | `danjoshiRoom.v1.youtube-channel.<handle>` | JSON cache `{ time, channelId }`, one-day freshness |
| Room | `danjoshiRoom.v1.youtube-live.<channelId>` | JSON cache `{ time, videoId }`, bounded by live lookup cache policy |
| Room + UFO catcher | `danjoshiRoom.ufoPrizeAlbum.v1` | JSON array of unlocked prize records; validated against `gft.json` |
| Room | `danjoshiMusicLibraryV1` | Music-player library JSON (likes, recents, legacy playlists and related user library data) |
| Music player | `danjoshiWrappedArtistImagesV1` | JSON object of cached artist artwork |
| Music player | `danjoshiWrappedAlbumImagesV1` | JSON object of cached album artwork |
| Music player | `jpSongUnavailableNotesV1` | JSON object of user-authored unavailable-song notes |

No IndexedDB or sessionStorage use was found in these four runtime documents in this pass. The room also has an in-memory prize-message cache; it is not a persistent storage key. The room's build preset snapshots include several other local keys, listed above, so those values must be included in any preset/export compatibility review.

#### D. iframe lifecycle and the important `srcdoc` path issue

The shared launcher creates a plain iframe (autoplay permission, strict-origin referrer policy, eager load, no scrolling). On close it navigates the frame to `about:blank`, removes it, and clears the viewport. The room separately manages open/close state, abort controllers, request counters, and 18-second readiness timeouts.

Music player and dress-up: the room fetches the full HTML from raw GitHub, validates a few marker strings, then assigns the result to `iframe.srcdoc`. UFO catcher follows the same pattern, with an optional Blogger-page fallback currently set to an empty string. The UFO page also has its own prize-catalogue load before launch; the room separately loads the same catalogue for the bookshelf.

**Path hazard:** a document loaded through `srcdoc` does not automatically use the fetched file's raw-GitHub URL as its base URL. Relative URLs inside the injected document resolve relative to the embedding document's base (unless the HTML supplies a `<base>`). A simple replacement of raw-GitHub asset URLs with `../assets/...` inside these fetched pages would therefore be unsafe. The cleanest candidate is to load the same-origin page directly using `iframe.src` (e.g. `pages/music-player.html`) and keep the existing readiness/message lifecycle. Validate that same-origin direct iframe loading preserves styling, app state, focus, audio arbitration, and message source checks before removing the fetch/validation path. If `srcdoc` is retained, it needs a deliberate base-URL strategy and a test for every nested asset/data request.

#### E. JSON-hosted media and configuration audit

A targeted review of the image and livestream JSON files found dependencies that are not visible from the HTML URL scan alone:

| Data file | Finding | Portability implication |
|---|---|---|
| `data/images/gft.json` | 42 prize image URLs; 39 point to `blogger.googleusercontent.com` | UFO prize art is still served by Blogger's image CDN. The game can run without Blogger HTML, but many prize images still depend on Blogger-hosted media. |
| `data/images/artrepo.json` | All 16 image URLs point to `blogger.googleusercontent.com` | Room artwork gallery data is portable, but its image files are not self-contained. |
| `data/images/oshirepo.json` | Both image URLs point to `blogger.googleusercontent.com` | Same dependency for the standee gallery. |
| `data/playlists/livestream.json` | Contains the YouTube livestream configuration and a populated `youtubeApiKey` field | The room reads this value and sends it in browser-side YouTube Data API requests. It is therefore public client configuration, not a secret. Verify that the key is restricted by allowed HTTP referrers and API scope/quota. If it is unrestricted or broader than intended, restrict or rotate it in Google Cloud Console. Do not move it into another public JSON file and assume that makes it secret. |
| `data/playlists/smule-catalog.json` | Contains 100 URL values in the catalogue | These include external Smule/YouTube-related media references; retain as external service data unless a separate media archival decision is made. |

This does not mean every Blogger-hosted image must be copied immediately. It means the migration has two distinct goals: remove Blogger as the app host, and decide whether Blogger-hosted image assets should remain external or be copied into `assets/`. The second decision may involve file size, ownership/rights, and whether the original image files are available.

#### F. Blogger coupling and other portability observations

- `references/MAIN.html` is unambiguously a Blogger theme: Blogger XML namespaces/template expressions (`b:`, `data:`, `expr:`), Blogger comment editor/action iframes, Blogger resource URLs, blog-feed usage, and the Blogger domain appear throughout. It remains reference/deployment material, not a file to transplant into the portable app.
- The four runtime documents do not contain direct Blogger-domain literals in this scan. The room does contain one comment describing a Blogger fallback for UFO catcher, but the fallback URL is currently blank. This is not proof that no runtime behaviour depends on Blogger-hosted assets: inspect the JSON image URLs and room-specific selectors/layout before declaring the runtime fully independent.
- The room's artwork thumbnail helper contains a comment about normalizing Blogger image URL formats. User-supplied and catalogued Blogger-hosted images may continue to load as external images, but the portable app must not require Blogger to serve its own HTML or application code.
- The room uses a hardcoded Jakarta coordinate in its Open-Meteo URL; this is a product/configuration choice rather than a hosting dependency, but should be reviewed separately before calling weather behaviour portable/personalizable.
- No relative `src=`/`href=` project file references or CSS `url(...)` asset declarations were found in the three mini-app documents during this scan. The room constructs most images and media URLs in JavaScript. This is a source scan, not a browser network trace.

**JSON media recheck — 2026-12-13:** I re-fetched and scanned all 19 JSON files currently under `data/` for embedded HTTP(S) URLs. The only Blogger image-CDN references are the three image catalogues listed above: 39/42 in `gft.json`, 16/16 in `artrepo.json`, and 2/2 in `oshirepo.json` (57 Blogger-hosted image references total). The other URL-bearing JSON files contain YouTube thumbnails/watch/channel links, Smule recording links, Twitch/YouTube livestream destinations, or other external artwork sources. No additional Blogger-hosted media dependency was found in the remaining playlist/catalogue JSON files. This was a source scan of the current JSON files, not a live URL availability check; it does not establish that the Blogger images are still reachable or that every image is licensed/available for copying.

**Source review pass 3 — 2026-12-13 (post-portability edits)**

Current default-branch files were fetched again after the relative-path changes. This is a source inspection only; it is not a browser network trace.

| File | Current finding | Status / follow-up |
|---|---|---|
| `pages/room.html` | No project-owned raw-GitHub URL remains. Project data/assets use `../data/...` and `../assets/...`; the mini-app pages use sibling filenames. | Source-level path conversion complete; verify from a local static server and from a non-root deployment path. |
| `pages/music-player.html` | No project-owned raw-GitHub URL remains. Playlist JSON uses `../data/playlists/` and local Smule audio uses `../assets/audio/smule/`. | Source-level path conversion complete; verify every playlist and fallback audio request at runtime. |
| `pages/ufo-catcher.html` | No project-owned raw-GitHub URL remains. Prize catalogue and BGM use `../data/...` and `../assets/...`. | Source-level path conversion complete; verify game boot, prize art and audio at runtime. |
| `pages/dress-up.html` | No project-owned raw-GitHub URL was found; the page has no project-local data fetch identified in this pass. | Direct page and room messaging still require runtime verification. |

No CSS `url(...)` asset declaration was identified in the reviewed runtime HTML files by the targeted source scan. This does not replace a browser network trace and does not cover dynamically created image/audio URLs.

The three image catalogues remain an explicit host-media dependency:

| Data file | Current Blogger CDN references | Meaning |
|---|---:|---|
| `data/images/gft.json` | 39 of 42 prize image URLs | UFO game code/data can load independently, but most prize artwork still comes from Blogger's image CDN. |
| `data/images/artrepo.json` | 16 of 16 image URLs | Room artwork gallery images remain Blogger-hosted. |
| `data/images/oshirepo.json` | 2 of 2 image URLs | Room standee gallery images remain Blogger-hosted. |

Do not bulk-download or rewrite these image URLs without checking original-file availability, image quality, licensing/ownership, and repository size. For the first portability milestone, treat them as external media dependencies and keep them documented; a later asset-migration decision can make the galleries self-contained. Other external integrations (Google Fonts, YouTube, Twitch, radio, weather, TheAudioDB) are also intentionally separate from project-owned resource paths.

The UFO loader's stale source comments and error text that described fetching/injecting a raw HTML file were corrected to describe direct page navigation. Commit: `c2df1ec0`. No loader behaviour was changed in that cleanup.

#### G. Storage schema follow-up — 2026-12-13

A focused source review of the current storage read/write paths adds these migration details:

- `danjoshiRoom.v1` is a JSON snapshot of the room state, plus `audio` preferences and `layoutVersion: 2`. The loader treats missing/older layout versions as legacy and applies a world-coordinate offset. It also maps the old `wallClock` prop ID to `analogClock`, normalizes props/inventory/instances, and migrates older decorations by inferring support attachment where possible.
- Room build presets are stored separately under `danjoshiRoom.v1.buildPresets`. Each preset contains a room-state snapshot and captured values for the poster-design, selected-art, standee, and personal-gallery keys. Restore writes those captured values back to localStorage and refreshes the live variables.
- `danjoshiMusicLibraryV1` currently writes a normalized object containing `likes` and `recents`. The loader also reads a legacy `playlists[].songs[]` structure and folds those songs into `likes`, then immediately calls the normalized save routine. That means legacy playlist containers are not preserved after this normalization. Before designing import/export or changing this logic, confirm whether any user-created playlist information beyond the flattened songs needs to survive.
- `danjoshiWrappedArtistImagesV1` and `danjoshiWrappedAlbumImagesV1` store cached artwork maps; `jpSongUnavailableNotesV1` stores user-authored unavailable-song notes. The room and UFO catcher share `danjoshiRoom.ufoPrizeAlbum.v1` for unlocked prizes.
- The room also stores desk notes/tasks, gallery selections and user-added image URLs, poster designs, media volume/mute preferences, audio-normalization marker, hourly-chime preference, meal check-ins, and YouTube lookup caches under the keys inventoried in section C.

This is still a source-level schema review, not a full versioned export/import specification. The music legacy-playlist normalization is a specific preservation question to resolve before any storage migration or cleanup.

**Remaining Phase 1 checks:** enumerate the full `danjoshiMusicLibraryV1` schema and room-state migration versions; verify YouTube API-key restrictions; inspect all dynamically assembled asset paths in a browser network trace; and test direct same-origin iframe loading under a local static server. The current source review pass 3 below updates the URL/CSS/JSON findings. Do not mark Phase 1 complete until the remaining checks and runtime verification are addressed.

**Current Phase 1 status:** in progress. The source-level inventory has been refreshed, but storage-schema review, API-key restriction verification, browser network inspection, and runtime/browser verification remain outstanding. Implementation has begun in `pages/room.html` and the existing mini-app pages: their direct-page loading and project-relative URL changes are recorded in the Phase 2 implementation checkpoint below. Do not treat those changes as browser-verified.

**Exit gate:** Every essential runtime dependency has an owner, a portability treatment, and a way to verify it.

### Phase 2 — Create the independent room copy

- [x] Copy the verified current room source to `pages/room.html`; do not move or delete the Blogger source.

**Copy checkpoint — 2026-12-13:** Created `pages/room.html` as an exact 606,410-character copy of `references/ROOM.html` (source blob SHA `ee1e6db998a5bf660e9a1f545299787b9bbde676`). Commit: `c5929743e2fe1264c0607da8454664d8ae5223a0`. This is a safe working copy only: it still contains the original raw-GitHub URLs and `srcdoc` loaders, so it is **not yet hosting-independent**. `references/ROOM.html` was not modified.
- [x] Remove Blogger wrapper/host assumptions from the standalone base; keep only generic full-viewport stage behaviour.
- [ ] Keep existing room state, furniture, camera, NPC, pets, Build Mode, audio, and app behaviour intact; verify this after the host-separation browser pass.
- [ ] Preserve initialization order, CSS cascade order, storage keys, message contracts, and media arbitration.
- [ ] Do not extract `room-core.js` or other modules as part of this copy unless a specific dependency makes it unavoidable.

**Implementation checkpoint — 2026-12-13**

- [x] Replaced the three mini-app HTML fetch + `iframe.srcdoc` loaders in `pages/room.html` with direct iframe navigation to the sibling pages `music-player.html`, `ufo-catcher.html`, and `dress-up.html`. The shared iframe lifecycle, readiness timeouts, and message-source checks remain in place.
- [x] Changed project-owned raw-GitHub resource URLs in `pages/room.html`, `pages/music-player.html`, and `pages/ufo-catcher.html` to relative paths.
- [x] Re-scanned those three files: zero `raw.githubusercontent.com` references remain, and `pages/room.html` has zero `.srcdoc =` assignments.
- [ ] Browser-test direct iframe loading, app readiness, audio arbitration, data fetches, and standalone navigation on a local static server.

Commits: room loader change `0b4f2aca`; relative paths in room `2172d946`, music player `bec99ebd`, and UFO catcher `61fc7c0b`; UFO loader message/comment alignment `c2df1ec0`.

**Important:** These are source-level changes only. They have not yet been browser-tested. The relative paths assume the intended repository layout: `pages/room.html` and the three mini-app pages share `pages/`, while `data/` and `assets/` remain at the repository root. The historical Blogger source under `references/` remains untouched.

**Exit gate:** The independent room opens locally through a static server and passes the baseline room interaction checks without relying on Blogger.

### Phase 3 — Make resource paths portable

- [x] Replace internal hardcoded GitHub raw URLs with project-relative URLs where appropriate in the independent room, music player, and UFO catcher.
- [x] Use document-relative paths consistently: `pages/room.html` uses `../` to reach root-level data/assets and sibling filenames for the mini-app pages.
- [ ] Check paths from `pages/room.html` and from every file under `pages/`; relative paths resolve from the requesting document, not from the repository root.
- [ ] Avoid root-relative paths that break when the app is hosted under a subpath.
- [ ] Keep genuinely external URLs external and document why they are needed.
- [ ] Verify JSON, images, audio, CSS, fonts, and iframe URLs load with correct status and MIME type.

**Exit gate:** No essential project-owned file needs a raw GitHub URL or Blogger URL to load.

### Phase 4 — Make each mini-app work in both contexts

For each app, test both direct navigation and room embedding.

- [ ] Music player: direct load, catalogue/data loading, playback UI, queue, local audio fallbacks, and graceful behaviour when no room parent exists.
- [ ] UFO catcher: direct load, game controls, prize unlocks, scrapbook, persistence, and graceful behaviour when no room parent exists.
- [ ] Dress-up: direct load, outfit selection and persistence/preview; room-hosted mode still updates the room NPC.
- [ ] Preserve existing `postMessage` message names and payloads unless the audit proves a change is necessary.
- [ ] Guard parent-window communication so direct mode does not throw errors or wait forever for a room handshake.
- [ ] Keep audio ownership rules correct when an app is embedded; standalone mode must not depend on a room audio coordinator.

**Exit gate:** All three pages work alone and when opened from the room, without duplicated app code.

### Phase 5 — Add the application entrances

- [x] Add root `index.html` as a minimal redirect to `pages/room.html` (browser verification still pending).
- [x] Add `index-blogger.html` as a compact Blogger wrapper/switcher based on `references/SWITCH1123-1817.html`; keep Blogger viewport CSS out of `pages/room.html`.
- [x] Decide that the standard root opens the room immediately, with no welcome screen or extra menu.
- [ ] Verify the redirect from a local server and a static-host root, including deployment under a subpath.
- [ ] Check refresh and back/forward behaviour after the redirect.
- [ ] Confirm the existing Blogger entry continues to reach the intended room and assets.

**Exit gate:** Visitors can enter DJ through either the standard static-host entry or the Blogger page, and both reach the same application implementation.

### Phase 6 — Protect user data across origins

A move from a Blogger domain to a different host changes the browser origin. Browser storage is isolated by origin; existing localStorage does not automatically appear on the new host.

- [ ] List every storage key and owning page.
- [ ] Record current schema/version and whether the data is user-created or generated.
- [ ] Identify important data that needs export/import (room layout, inventory, music library/likes/notes, UFO prize progress, and other user-created state).
- [ ] Design a user-controlled export/import format before cutover.
- [ ] Validate imported data and avoid overwriting newer local data without confirmation.
- [ ] Test import/export with representative existing data.

**Exit gate:** The user can move important data deliberately; switching hosts does not silently discard it.

### Phase 7 — Test local and hosted previews

- [ ] Test using a local static HTTP server. Do not use `file://` as the acceptance environment because fetches, modules, and browser security rules differ.
- [ ] Deploy a preview to a free static host only after local checks pass.
- [ ] Verify the same build on at least one second static host or a different base path to expose hidden provider assumptions.
- [ ] Test desktop and mobile layouts, audio, YouTube embeds, app messaging, reloads, and storage.
- [ ] Compare the independent room against the Blogger fallback.
- [ ] Keep a record of browser/device combinations and failures.

**Exit gate:** The independent build behaves consistently on a local server and a hosted static preview.

### Phase 8 — Optional companion experiments

Only after the regular browser app is stable:

- [ ] Prototype a compact Document Picture-in-Picture companion view.
- [ ] Feature-detect support and retain the ordinary page when unsupported.
- [ ] Test user gesture requirements, lifecycle, resizing, input, audio, and state synchronization.
- [ ] Consider Tauri only if there is a clear desktop-specific need and a realistic cross-platform test plan.

**Exit gate:** Optional packaging never becomes a requirement for the browser application.

### Phase 9 — Cutover decision

- [ ] Review the acceptance checklist below.
- [ ] Confirm user data export/import works.
- [ ] Confirm the Blogger fallback remains accessible.
- [ ] Compare known behaviour and visuals against the baseline.
- [ ] Switch the public entry link only after explicit approval.
- [ ] Keep the fallback until the independent version has been used successfully.

**Exit gate:** The independent version is accepted; Blogger is not removed merely because the new page loads.

## 6. Acceptance checklist

The portable version is not ready to replace the Blogger entry point until all essential items are checked:

- [ ] Root `index.html` redirects to `pages/room.html` on a static host, including when deployed under a subpath.
- [ ] Existing Blogger entry continues to launch the intended room and assets.
- [ ] The room runs without Blogger theme markup, widgets, or page wrappers.
- [ ] Essential project-owned assets/data do not rely on Blogger or hardcoded GitHub raw URLs.
- [ ] Paths work from root and nested pages, including a deployment under a subpath.
- [ ] UFO catcher works embedded and directly.
- [ ] Music player works embedded and directly.
- [ ] Dress-up works embedded and directly.
- [ ] Room/app messaging and audio ownership are correct.
- [ ] YouTube playback, blocked-video handling, local audio fallbacks, and queue behaviour are checked.
- [ ] User-created data can be exported and imported without silent loss.
- [ ] Desktop and mobile checks pass.
- [ ] Blogger fallback remains available until the cutover is accepted.

## 7. Explicitly out of scope for the first milestone

- Rewriting the room into a framework.
- Extracting every room subsystem into modules.
- Redesigning the UI or changing room features.
- Duplicating mini-apps for standalone use.
- Building a backend, account system, database, or paid service.
- Requiring GitHub Pages, Cloudflare, or any one host.
- Requiring Document PiP, Tauri, Electron, an EXE, or an APK.

## 8. Working rules

1. Audit first; do not guess what a URL or host integration does.
2. Make one small, reviewable change at a time.
3. Keep the Blogger implementation as the rollback/reference until parity is demonstrated.
4. Preserve behaviour and user data before improving structure.
5. Do not combine portability work with unrelated cleanup or visual changes.
6. Update this checklist when work is completed, blocked, or a decision changes.
7. Report what was actually tested; syntax checks are not browser parity.

**Guiding principle:** DJ should belong to the project, not to Blogger or any other host. A host should be replaceable without rewriting the application.

## Repository JSON loading across Blogger and standalone pages

The media/data JSON files are stored in the repository under `data/`. The standalone room at `pages/room.html` now uses document-relative paths (`../data/`, `../assets/`, and sibling mini-app filenames) and does not retry against GitHub or Blogger-specific URLs. The two mini-app pages still retain raw-GitHub JSON fallbacks for cases where their relative data paths cannot resolve in a Blogger-pasted deployment. The Blogger wrapper separately fetches the standalone HTML documents from GitHub.

The fallback is currently implemented in:
- `pages/music-player.html` and `pages/ufo-catcher.html`: app-specific JSON loaders for their playlist/catalogue data.
- `pages/music-player.html`: the common `getJson()` loader used by the music-player playlist/catalogue JSON files.
- `pages/ufo-catcher.html`: the prize catalogue loader used when the arcade is opened on its own.

`pages/room.html` intentionally does **not** contain this fallback; it loads the repository JSON files through relative paths only. The remaining fallback logic in the mini-app pages is a separate portability cleanup item and has not been removed in this room-only separation pass.

The JSON files themselves were parsed successfully from the repository during this audit:
- `data/images/artrepo.json` — 16 artwork URLs.
- `data/images/oshirepo.json` — 2 avatar URLs.
- `data/images/gft.json` — 42 prize entries.
- Music-player data checked: `smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`, `jp-song-unavailable-active.json`, and `jp-song-catalog.json`.

**Important distinction:** removing the room's Blogger logic does not migrate image files embedded in the JSON catalogues. The art, standee, and prize catalogues still contain externally hosted image URLs (mostly Blogger image CDN URLs); those image assets need a separate availability audit. Network access was unavailable during this source cleanup, so no live image URL checks or browser runtime tests are claimed.

**Blogger deployment note:** `index-blogger.html` is the Blogger-specific copy/paste wrapper modeled on `references/SWITCH1123-1817.html`. It loads `pages/room.html` or `pages/ufo-catcher.html` from GitHub into one iframe and adds a base URL for project-relative resources. `pages/room.html` remains the clean standalone application. The historical `references/ROOM.html` remains untouched. Repository commits do not automatically update an already-published Blogger page; the wrapper must be copied into Blogger deliberately when it changes.

## Local browser smoke test — 2026-12-13

The user tested the independent room before its move to `pages/room.html` through a local HTTP static server (Python's `http.server`), rather than opening the file directly with `file://`. They report that the room works as expected and specifically confirmed that the embedded music player is working inside the room.

The user subsequently confirmed that the three mini-apps (music player, UFO catcher, and dress-up) were also tested directly outside the room and worked successfully. The room and embedded-app checks, plus standalone mini-app opening, are therefore user-reported successful local runtime smoke tests.

This is **not** a complete acceptance test. Individual JSON/image/audio network requests, YouTube playback/error-153 behaviour, audio arbitration under all media-switching scenarios, storage persistence across reloads, mobile layout, deployment under a non-root path, and Blogger deployment have not all been independently verified. Continue with those checks before declaring migration parity.


**Host-separation checkpoint — 2026-12-13**

- [x] Replaced the initial duplicated-room draft of `index-blogger.html` with a compact SWITCH-style Blogger wrapper. It loads the canonical standalone pages rather than embedding another copy of the room.
- [x] Cleaned the standalone room (now `pages/room.html`): removed Blogger theme/post-wrapper CSS selectors, Blogger-specific stage and app-overlay reparenting, the Blogger/raw-GitHub JSON fallback, the optional Blogger UFO fallback URL, and Blogger-only attribution/commentary. Generic fullscreen stage sizing and ordinary relative JSON loading remain. Commit: `0957a2610e2029a7b64c8293fa05bca19ae07ca7`.
- [x] Confirmed by source scan that `pages/room.html` contains no remaining Blogger-specific strings, Blogger wrapper selectors, DOM reparenting, or raw-GitHub fallback references.
- [ ] Re-test the standalone room after this separation, especially stage scaling, app overlays, JSON loading, and embedded mini-apps.
- [x] Keep `index-blogger.html` as a wrapper only; room and mini-app behavior remain maintained in their own canonical pages.

This checkpoint is a source-level cleanup, not a browser-verified regression pass.

**Room file move — 2026-12-13**

- [x] Moved the standalone room from the repository root to `pages/room.html`.
- [x] Updated room-relative project paths: root-level data and assets now use `../data/` and `../assets/`; mini-app URLs now use sibling filenames.
- [x] Updated root `index.html` to redirect to `pages/room.html`.
- [x] Updated the README, room module/dependency docs, hosting architecture, and Blogger source note.
- [ ] Re-test the moved room through the local HTTP server. Previous smoke tests were performed before this move and do not verify the new paths.


**Blogger wrapper correction — 2026-12-13**

- [x] Replaced the oversized duplicated-room version of `index-blogger.html` with a compact wrapper based on `references/SWITCH1123-1817.html`.
- [x] Added DAN/UFO switching through one iframe, canonical raw-GitHub URLs for `pages/room.html` and `pages/ufo-catcher.html`, and a dynamic `<base>` element so fetched pages resolve `../assets/`, `../data/`, and sibling mini-app paths correctly.
- [x] Initially retained the reference file's local/GitHub testing toggle and viewport/fullscreen bridge; the local-testing controls were subsequently removed in the Blogger wrapper simplification checkpoint below.
- [x] Checked the wrapper script for JavaScript syntax; this does not replace testing the snippet inside Blogger.
- [ ] Test the wrapper locally in both LOCAL and GITHUB modes, then test the copied snippet in an actual Blogger page.


**Blogger wrapper simplification — 2026-12-13**

- [x] Removed the local/GitHub mode toggle and all source-diagnostic UI from `index-blogger.html`.
- [x] Removed local-mode storage and local-file fallback logic. The wrapper now always fetches the canonical `pages/room.html` and `pages/ufo-catcher.html` documents from the repository.
- [x] Kept the functional DAN/UFO scene switcher, one iframe, dynamic base-URL injection for relative assets/data/sibling pages, viewport synchronization, fullscreen bridge, and UFO close message handling.
- [x] Checked the wrapper script syntax and scanned for local-mode/debug-control remnants. Browser testing in Blogger is still required.


**Blogger room-only entry and CDN resource fallback — 2026-12-13**

- [x] Simplified `index-blogger.html` to a single room iframe. Removed the DAN/UFO switcher buttons as well as all diagnostic/local-mode UI; the UFO catcher remains accessible from inside the room.
- [x] The wrapper now fetches the canonical room page from jsDelivr and sets the fetched document's base URL to the repository's `pages/` directory on jsDelivr. This makes `../data/`, `../assets/`, and sibling mini-app paths resolve against the repository CDN rather than the Blogger page.
- [x] Added a jsDelivr fallback to the room's shared JSON loader, and changed the music-player and UFO-catcher JSON fallback URLs from raw GitHub to jsDelivr.
- [x] Changed the ukulele recording URL to an explicit jsDelivr asset URL. The repository tree confirms that `assets/audio/ukulele/uk1.m4a` exists.
- [x] Confirmed the repository contains `data/images/gft.json`, `data/images/artrepo.json`, `data/images/oshirepo.json`, and `data/playlists/livestream.json` / `utbep.json`.
- [ ] Browser-test the updated Blogger snippet and inspect Network responses for those JSON files and the ukulele recording.
- [ ] The current repository tree does **not** contain a `music-html/` directory, and the current room/music-player sources do not reference that directory by name. Its intended contents/source need to be identified before it can be repaired or migrated.


**Blogger iframe-origin correction — 2026-12-13**

- [x] Replaced the wrapper's fetch-and-`srcdoc` loader with direct navigation of the single room iframe to the jsDelivr-hosted `pages/room.html`.
- [x] Removed dynamic `<base>` injection; the room document now resolves its own relative URLs from its real hosted URL.
- [x] Kept viewport synchronization and the room's existing app-launch code.
- [x] The change is intended to keep the room and its nested dress-up, music-player, and UFO-catcher iframes on the same jsDelivr origin. This preserves shared origin-scoped browser storage and app integration.
- [ ] User-test all three app launchers in the actual Blogger page. This source change is not yet browser-verified.

**Why this correction was needed:** a document loaded through `iframe.srcdoc` inherits the embedding Blogger page's origin. A `<base href="https://cdn.jsdelivr.net/...">` changes relative URL resolution, but it does not change that origin. Nested app pages loaded from jsDelivr were therefore cross-origin from the room document. Direct iframe navigation gives the room its actual jsDelivr origin, matching the nested app pages.

This checkpoint supersedes the earlier Blogger-wrapper notes above that describe loading the room through `fetch()`, `srcdoc`, or dynamic base injection.


**Blogger iframe-origin correction rollback — 2026-12-13**

- The direct `iframe.src` experiment was reverted after the user reported that the hosted room document displayed as plain text and the room failed to load.
- `index-blogger.html` has been restored to the prior fetch-and-`srcdoc` implementation (the room-only wrapper with CDN JSON/audio fallbacks). The prior implementation was known to load the room, although embedded app launching remained faulty.
- The direct-navigation experiment is not an accepted solution. Do not reintroduce it without first verifying the CDN response's HTML MIME type and testing the actual Blogger page.
- The earlier “Blogger iframe-origin correction” entry above describes an attempted change, not the current implementation; this rollback note supersedes it.


**Blogger embedded-app loading fix — 2026-12-13**

- [x] Keep the working room wrapper strategy: fetch `pages/room.html` as text, inject the repository `/pages/` base URL, and mount it in the wrapper iframe with `srcdoc`.
- [x] Change the room's dress-up, music-player, and UFO-catcher launchers to fetch each standalone app HTML as text and mount it in the app iframe with `srcdoc`.
- [x] Inject the same repository `/pages/` base URL into each fetched app document so its relative `../data/`, `../assets/`, and sibling-page references resolve from the repository structure.
- [x] Add abortable loading, request checks, and explicit fetch errors so a slow or stale app load cannot replace a newer/closed app window.
- [ ] User-test all three app launchers in the actual Blogger page. This change is committed but not browser-verified in Blogger.

**Reason:** direct navigation of a jsDelivr `.html` URL can display the response as plain text when the CDN serves it with a text MIME type. Fetching the HTML source and assigning it to `iframe.srcdoc` makes the browser parse it as a document. The injected `<base>` keeps the app's relative data and asset URLs anchored at the repository's `/pages/` directory. The app-to-room integration continues to use the existing `postMessage` handshake.

## Local-first development focus — 2026-12-15

The immediate development focus is local verification through a local HTTP static server. Blogger deployment, jsDelivr delivery/cache behaviour, and hosted-preview comparisons are parked for now; they are not the next acceptance gate. This is a sequencing decision, not a decision to delete the Blogger wrapper or abandon the hosting-independent goal. Keep Blogger-specific work isolated and return to it after the standalone application is stable.

Do not make runtime changes merely to advance this checklist. Complete the source audit first, then verify the existing implementation locally and fix only demonstrated problems.

## Current-source portability audit — 2026-12-15 (first pass)

Reviewed the current `main` versions of:

| File | Blob SHA |
|---|---|
| `pages/room.html` | `95cb5092142d586676925773afa53e979d58b891` |
| `pages/music-player.html` | `5befe6720e7b967b0bad71f0c8c8bf2fe38b35a7` |
| `pages/ufo-catcher.html` | `4f285661a80900964bc949acbcebe2cbc67f841f` |
| `pages/dress-up.html` | `b3bd1404d7403e011938c71d7cd4c75d9c927903` |
| `index.html` | `595d915cfbc02f9a307ec951995954de19a80bb7` |
| `index-blogger.html` | `7f21f7b6787ab4222529949b845479b54d765019` |

This is a source inspection, not a complete audit or browser test.

### Findings that need to be reflected in the remaining audit

| Area | Current source finding | Classification / next action |
|---|---|---|
| Room JSON loading | `pages/room.html` resolves a project-relative URL against `document.baseURI`, then retries against `https://cdn.jsdelivr.net/gh/5kGsKoasaU/DJ@main/` if the first request fails (around line 1987). | GitHub/CDN-host-coupled fallback. Verify whether any current local workflow needs it; do not remove until the loader's callers and Blogger compatibility are fully traced. |
| Music-player JSON loading | `pages/music-player.html` tries the supplied relative URL, then retries through jsDelivr `@main` (around lines 2123–2131). | GitHub/CDN-host-coupled fallback. Inventory every caller and confirm the relative path works from the app document on a local server. |
| UFO catalogue loading | `pages/ufo-catcher.html` similarly tries a relative URL and then jsDelivr `@main` (around lines 1898–1907). | GitHub/CDN-host-coupled fallback. Verify local catalogue loading before considering removal. |
| Mini-app navigation | The room defines sibling-page URLs (`music-player.html`, `dress-up.html`, `ufo-catcher.html`) relative to `pages/room.html`. The Blogger wrapper currently rewrites room launch code and fetches app HTML into `srcdoc`. | Relative app navigation is portable in the standalone room. The wrapper rewrite is Blogger-only and remains parked. |
| Third-party services | Source references Google Fonts, YouTube iframe/API and thumbnails, Twitch player, TheAudioDB artwork lookup, StreamAudio radio, and YouTube Data API. | External-service dependencies, not project-host dependencies. Record which are optional, which require network access/API configuration, and their failure behaviour. |
| Browser storage | Room key family begins with `danjoshiRoom.v1` and includes desk notes/tasks, build presets, media volume/mute, audio-normalization migration state, artwork/standee URLs, poster designs, hourly chime, and meal check-ins. Music player uses `danjoshiMusicLibraryV1`, `danjoshiWrappedArtistImagesV1`, `danjoshiWrappedAlbumImagesV1`, and `jpSongUnavailableNotesV1`. UFO catcher uses `danjoshiRoom.ufoPrizeAlbum.v1`. | Origin-scoped user data. Complete the exact schema/ownership inventory and export/import design before any host cutover. Dress-up currently exchanges outfit state with the room and does not independently persist it. |
| Room/app messaging | All three app pages use `postMessage`; receiver handlers check `event.source` against `window.parent` or the expected iframe. Messages currently target `*`. | Shared integration contract. Inventory every discriminator and payload at both ends; test direct-open behaviour and embedded handshakes locally. Do not change message names or origins as part of the audit. |
| Entry points | Root `index.html` is the standard local/static entry; `index-blogger.html` remains a separate Blogger-specific wrapper. | Keep the standard local path independent of Blogger. Blogger is parked, not removed. |

### Documentation correction

Some earlier prose in this document says the standalone room and mini-apps no longer retry through GitHub/CDN URLs. That statement is not accurate for the current source: the room, music player, and UFO catcher still contain jsDelivr `@main` fallback loaders. The findings above supersede that broad claim. The fallback code is not proof that the local relative paths fail; that must be established by local network inspection.

### Audit work still outstanding

- [ ] Trace all callers of the three JSON loaders and list every JSON/data file requested.
- [ ] Enumerate all CSS `url(...)`, image/audio/video URLs, dynamically built URLs, and external font/service requests.
- [ ] Inventory every `postMessage` discriminator, payload fields, sender, receiver, and lifecycle timing.
- [ ] Complete the exact storage-key/schema inventory, including generated versus user-created values.
- [ ] Inspect iframe creation, load/readiness timeout, abort, close/reopen, and media ownership paths.
- [ ] Verify local relative paths and resource status/MIME types using a local HTTP server.
- [ ] Classify each remaining dependency and record its local verification result.

**Phase 1 remains in progress.** No runtime files were changed during this audit pass.

### Loader callers and data inventory — source review pass 2

The current shared JSON-loader callers are:

| Page | Loader callers | Project data requested |
|---|---|---|
| `pages/room.html` | Room prize catalogue, JP song catalogue, artwork repository, livestream playlist JSON, TV playlist JSON, oshi/standee repository | `data/images/gft.json`, `data/playlists/jp-song-catalog.json`, `data/images/artrepo.json`, `data/playlists/livestream.json`, `data/playlists/utbep.json`, `data/images/oshirepo.json` |
| `pages/music-player.html` | Smule catalogue, albums, Wrapped archive, JP Top 100, uploader romanization, title romanization, resolved unavailable-song list, JP song catalogue | `data/playlists/smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`, `jp-song-catalog.json` |
| `pages/ufo-catcher.html` | Prize catalogue | `data/images/gft.json` |

The room's playlist and catalogue requests use the same `fetchRepoJsonResponse()` helper as its other repository JSON requests. The room also makes direct API fetches to YouTube Data API endpoints and TheAudioDB endpoints; those are not project JSON loader calls.

### External service inventory — source review pass 2

| Service | Current use | Portability treatment |
|---|---|---|
| Google Fonts | Press Start 2P, Noto Sans JP, Noto Sans Symbols 2 | Optional visual dependency; local fallback font stacks exist but should be visually checked offline. |
| YouTube | IFrame API, video embeds, thumbnails, watch/share links, Data API v3 channel/search requests | External media integration. Test playback and API failure separately from project asset loading. The Data API key is read from `data/playlists/livestream.json`; verify its Google Cloud referrer/API restrictions outside the repository. |
| YouTube no-cookie | UFO catcher video playback embeds | External media integration; subject to browser/network/embed restrictions. |
| Twitch | Player script and embeds in the room TV feature | Optional external media integration; test failure and absence of the service. |
| TheAudioDB | Music-player artist and album artwork lookup | Optional metadata/artwork lookup; the music UI must tolerate failed requests. |
| StreamAudio | Radio stream URL in the room | External live audio source; cannot be made available by hosting the project files alone. |
| jsDelivr | Fallback source for project-owned JSON in the room, music player and UFO catcher | Hosting-provider coupling that remains in runtime source. Verify the relative path locally, then decide whether the fallback is still required for any supported deployment. |

The scan also found YouTube thumbnail URL construction in the music player and UFO catcher. These URLs are external media thumbnails, not project-owned image files. SVG namespace URLs (`http://www.w3.org/2000/svg` and XLink namespace identifiers) are markup namespaces, not network dependencies.

### Room/app launch and message-path notes — source review pass 2

The standalone room currently uses sibling page URLs for its three app frames: `music-player.html`, `dress-up.html`, and `ufo-catcher.html`. These resolve under `pages/` when the room is served from `pages/room.html`. The room source creates and removes app iframes, waits for readiness messages, and has readiness timeouts and abort/request tracking for app loads. The Blogger wrapper has separate source rewriting and `srcdoc` app mounting logic; it is outside the local-first test path.

Observed message discriminators in the current source include:

- Music player: `musicReady`, `musicRoomState`, `musicGetLikeState`, `musicLikeState`, `musicToggleLike`, `musicRefreshLikes`, `musicOpenUploader`, `musicPlay`, `musicStop`, `musicPrevious`, `musicNext`, `musicToggle`, `closeMusicPlayer`.
- Dress-up: `dressUpReady`, `dressUpState`, `dressUpApplyOutfit`, `closeDressUp`.
- UFO catcher: `ufoReady`, `roomPrizeAlbumSync`, `roomOpenScrapbook`, `prizeAlbumUpdated`, `closeUfo`.

The room's receivers check that the message source is the relevant iframe's `contentWindow`; app receivers check that the source is `window.parent`. The current messages use wildcard target origins. This is an observed implementation detail, not a recommendation to change the protocol during portability work.

### Source comments needing cleanup later

The room's JSON loader comment still describes a Blogger wrapper setting the document base to jsDelivr, and another comment describes a Blogger-specific YouTube playback distinction. These comments should be checked against current runtime behaviour during a later focused documentation/code cleanup. They are not, by themselves, evidence of active Blogger dependencies.

**Pass 2 remains source-only.** The local HTTP-server resource/network inspection and browser interaction checks are still outstanding; no runtime changes were made.

### Step 1 — project-owned relative asset paths

Source inspection identified these explicit project-owned relative references:

| Page | Relative references |
|---|---|
| Room | `../data/images/gft.json`, `../data/images/artrepo.json`, `../data/images/oshirepo.json`; `../data/playlists/jp-song-catalog.json`, `../data/playlists/livestream.json`, `../data/playlists/utbep.json`; `../assets/audio/ukulele/uk1.m4a` |
| Music player | Shared data prefix `../data/playlists/`; the page requests its playlist/catalogue JSON files through this prefix. |
| UFO catcher | `../data/images/gft.json`; `../assets/audio/bgm/nocturneop9no2chopin8bitclassics%20.m4a` |
| Dress-up | No explicit relative asset URL found in this pass. |

The room's main BGM track list is defined inline in `pages/room.html`; it was not identified as a separate project-file URL in this scan. Artwork and prize images are largely supplied by JSON catalogue entries, so their final URLs are data-driven rather than fixed in the HTML. User-added artwork/standee URLs are stored in localStorage and are external HTTPS URLs by design.

No relative CSS `url(...)` asset references were identified in this pass. This is a source-text scan, not proof that every runtime-generated resource has been captured.

**Step 1 result:** the explicit relative paths are anchored from the `pages/` directory and are structurally consistent with the current page locations. Actual HTTP status, MIME type, and successful media decoding still require local-server verification. No code changes were made.

### Step 2 — verify referenced project data files exist and parse

Checked the repository's current `main` directory listings and fetched every JSON file identified as a project-data dependency in Step 1.

**Result: all 13 referenced JSON files exist and parse as valid JSON.** The files were:

- `data/images/`: `gft.json`, `artrepo.json`, `oshirepo.json`.
- `data/playlists/`: `jp-song-catalog.json`, `livestream.json`, `utbep.json`, `smule-catalog.json`, `albums.json`, `spotifywrapped.json`, `JPtop100.json`, `uploader-romaji.json`, `title-romaji.json`, `jp-song-unavailable-resolved.json`.

The largest checked file was `jp-song-catalog.json` (about 1.99 MB of fetched UTF-8 JSON text). The JSON parser accepted it successfully. The directory listing also shows adjacent source/support files such as `smule.json`, `smule-metadata.json`, `jp-song-unavailable-active.json`, `jp-song-unavailable.json`, `wsilt1.json`, and `wsilt2.json`; these were not counted as direct callers in this step.

**Step 2 result:** no missing referenced JSON files and no JSON syntax errors were found. This verifies repository presence and parseability only; it does not verify local HTTP responses, runtime schema assumptions, or external URLs contained inside the JSON.

No runtime files were changed.

### Step 3 — verify local audio asset files exist

Checked both audio paths identified in Step 1 against the repository's current `main` branch. GitHub returned both files when requested as base64 (binary audio cannot be decoded as UTF-8 text):

- `assets/audio/ukulele/uk1.m4a` — present; blob `2acef8c96095498644299495447428fcc6633eb5`.
- `assets/audio/bgm/nocturneop9no2chopin8bitclassics .m4a` — present; blob `0da9ffd04cf23e63e486a6ede01da9bb5ab03790`. The filename contains a space before `.m4a`, matching the URL-encoded space in the source reference.

**Step 3 result:** both referenced audio files exist. This confirms repository presence, not successful browser decoding or playback.

No runtime files were changed.
