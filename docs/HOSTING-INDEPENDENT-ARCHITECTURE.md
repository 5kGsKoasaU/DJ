# DJ Hosting-Independent Architecture Plan

**Status:** Planning reference — not an implementation specification  
**Repository:** `5kGsKoasaU/DJ`  
**Last updated:** 2026-12-12

## 1. Purpose

Make DJ a portable, browser-first application that can be hosted on Blogger, GitHub Pages, Cloudflare, another static host, or a local development server without depending on any one provider's proprietary runtime.

The long-term product direction is a cozy desktop companion for parallel working: the room can remain open while someone studies, draws, codes, or does other work. The normal browser experience should remain available without requiring visitors to download or install anything. An optional floating companion using the browser's Document Picture-in-Picture API can be explored where supported.

**Cost constraint:** The project should not require a paid hosting plan, paid backend, subscription, or paid distribution service to remain usable. Prefer static hosting and browser-side functionality. Free tiers can change; portability is the protection, not a promise that any provider will remain free forever.

## 2. Core architectural decision

Keep DJ as a collection of ordinary web files (HTML, CSS, JavaScript, JSON, images, and audio). Do not introduce a frontend framework or desktop wrapper just to achieve hosting independence.

Separate the application from the hosting page:

- The repository is the source of truth.
- The application should run directly from its own entry point.
- A host should only serve the files; it should not be responsible for application logic.
- Avoid making the application depend on Blogger DOM structure, Blogger widgets, or a particular provider's server-side features.

This is a gradual migration. The existing Blogger version should remain available and working as a reference/fallback until the independent version has been tested.

## 3. Proposed application structure

The exact final paths must be confirmed against the current repository before moving files. This is the intended shape, not an instruction to reorganize everything immediately.

```text
DJ/
├── index.html                 # Application entrance / navigation
├── room.html                  # Independent main room
│
├── pages/
│   ├── music-player.html      # Music player
│   ├── ufo-catcher.html       # UFO catcher
│   └── dress-up.html          # Closet / dress-up
│
├── assets/
│   ├── audio/
│   ├── images/
│   └── ...
├── css/                       # Shared styles, if separation is useful
├── data/
│   └── playlists/
├── scripts/                   # Build and data-generation scripts
├── tests/
├── docs/
└── references/
    ├── ROOM.html              # Existing Blogger-compatible room source
    └── MAIN.html              # Existing Blogger theme/source reference
```

The current repository has used `references/ROOM.html` as the room source and has separate mini-app pages under `pages/`. Confirm the current default-branch tree before implementing this proposed layout. Do not overwrite or discard existing files merely to match the diagram.

### Entry point and navigation

`index.html` should be the front door for DJ. It may show a simple landing/menu screen or direct visitors into the room. The room and mini-apps remain separate pages.

Navigation should use ordinary links or explicit application navigation. Avoid loading an entire page's source as text and injecting it into another document unless there is a demonstrated reason to preserve that integration pattern.

### Room page

The independent `room.html` should contain the actual room application without depending on Blogger's page layout, theme, or wrapper. The Blogger-specific version should remain in `references/` until the replacement is validated.

## 4. Mini-applications

Treat the pages under `pages/` as peer mini-applications. The music player, UFO catcher, and dress-up page follow the same broad architectural pattern: each is a separate HTML application that can be opened directly and can also be launched from the room with room-specific integration.

Do not give one mini-app a separate hosting architecture merely because its features differ. Keep each implementation in one place; do not duplicate app logic inside `room.html` or create parallel copies for standalone mode.

Each mini-app has its own feature-specific responsibilities and dependencies:

| Mini-app | Feature-specific responsibilities |
|---|---|
| `pages/music-player.html` | Music playback, playlists/catalogues, queue and media coordination with the room. |
| `pages/ufo-catcher.html` | Arcade game, prize collection/scrapbook and arcade audio coordination with the room. |
| `pages/dress-up.html` | Closet/dress-up interface and outfit selection coordination with the room. |

The shared architectural requirements are:

1. **Opened from the room:** preserve the existing room integration, including the iframe lifecycle, message protocol, shared state expectations, close behavior and audio coordination where applicable.
2. **Opened directly:** work as a standalone page with sensible behavior when no parent room exists.
3. **Shared source and data:** reuse each page's existing implementation and shared project data rather than maintaining duplicate standalone and embedded versions.

Before changing the integration, inspect and document the iframe lifecycle, `postMessage` message names and payloads, origin handling, close behavior, persistence and audio ownership for all three mini-apps. Preserve existing contracts unless a specific defect requires a change.

## 5. Hosting independence requirements

### Resource URLs

Audit every resource reference, including:

- HTML links and navigation
- CSS `url(...)` references
- JavaScript `fetch()` calls and dynamic imports
- images, audio, fonts, video thumbnails, and icons
- JSON catalogues and playlist data
- iframe sources and embed URLs
- generated data and workflow output paths

Prefer paths within the deployed application over hardcoded URLs tied to a particular host or Git branch. Choose a consistent path strategy that also works if the site is deployed beneath a subpath; do not blindly replace every URL with a root-relative path.

External services such as YouTube may remain external where the feature genuinely requires them. Hosting independence does not mean eliminating all third-party services; it means the core application is not coupled to one hosting provider.

### Browser origin and saved data

Moving from a Blogger origin to another domain changes the browser origin. Existing `localStorage`, IndexedDB, and other origin-scoped data do not automatically move with the site.

Before migration:

- Inventory every storage key and its purpose.
- Preserve existing key names and data formats where practical.
- Design an export/import or one-time migration path for important room layouts, inventory, playlists, and other user-created data.
- Do not silently clear or overwrite user data.
- Test storage behavior on the new origin and in standalone mini-app pages.

### Host-specific code

Identify and isolate Blogger-only code, including assumptions about the parent page, Blogger theme styles, page dimensions, injected markup, and host-provided scripts. Remove it only from the independent application after confirming what it does. Keep the Blogger reference version intact during the migration.

### Static-first operation

The application should work with static files and browser APIs wherever practical. Do not add a database, server, authentication service, edge function, or paid API unless a required feature cannot reasonably be implemented client-side.

A local test should use a static development server. Opening `index.html` through `file://` is not a reliable test for pages that use `fetch()`, modules, or other origin-restricted browser features.

## 6. Document Picture-in-Picture (optional companion mode)

Document Picture-in-Picture is a progressive enhancement, not a hosting feature and not a requirement for the main application.

Potential experience:

- The full room remains available in the normal browser tab.
- A user-initiated action opens a compact companion window.
- The PiP document contains a purpose-built compact room/companion interface.
- State changes are synchronized between the main page and PiP window.
- If unsupported or unavailable, DJ continues to work normally without PiP.

Important limitations to account for:

- Support differs by browser and platform.
- The API requires a user gesture and secure context.
- The PiP window is controlled by the browser; the page cannot freely position it like a native desktop window.
- The PiP window is tied to the originating page/document lifecycle.
- It is not equivalent to unrestricted always-on-top native window functionality.

Do not assume that the full room can simply be moved into PiP unchanged. Prototype a small, focused companion view first and test browser support, audio behavior, input, resizing, and state synchronization.

## 7. Optional desktop packaging

A desktop wrapper such as Tauri may be evaluated later, but it is not part of the initial migration.

If pursued, it should package the same independent web application rather than become a separate codebase. Treat macOS, Linux, and Windows support as platform-specific validation work; do not assume compatibility based only on the framework's marketing claims.

Do not make desktop installation a prerequisite for the regular browser experience.

## 8. Migration plan

Work incrementally and keep the current Blogger version usable throughout.

1. **Repository audit**
   - Inspect the current default branch and identify the real application entry points.
   - Map Blogger dependencies, asset paths, data loading, storage keys, iframe integrations, and build workflows.
   - Record current behavior and known constraints before changing code.

2. **Independent room prototype**
   - Create an independent room page from the current source.
   - Remove only the Blogger wrapper assumptions needed for standalone operation.
   - Preserve room mechanics, visuals, and existing data formats.

3. **Portable resource loading**
   - Replace host- and branch-specific internal asset/data URLs with a consistent application-local path strategy.
   - Verify nested pages resolve assets correctly.

4. **Standalone mini-app checks**
   - Verify all three mini-apps (music player, UFO catcher and dress-up) both directly opened and launched through their existing room entry points.
   - Preserve each app's messaging, lifecycle, persistence and audio coordination.

5. **Entry point**
   - Add `index.html` and decide whether it is a landing/menu page or redirects into the room.
   - Verify all navigation works from the root and nested pages.

6. **Data preservation**
   - Inventory and test local persistence.
   - Implement and test export/import or migration for origin-scoped user data before asking anyone to switch.

7. **Local and hosted preview**
   - Test with a local static server.
   - Deploy a preview to a free static host without making it the only copy.
   - Test on desktop and mobile, including media playback and YouTube behavior.

8. **Document PiP prototype**
   - Add an optional, feature-detected PiP companion only after the independent room is stable.
   - Keep a graceful fallback for unsupported browsers.

9. **Cutover decision**
   - Compare the hosted preview against Blogger.
   - Switch the public link only after the required tests pass and user data migration is understood.
   - Keep the Blogger version as a fallback until confidence is high.

## 9. Acceptance checklist

The independent version is not ready to replace Blogger until:

- [ ] The application opens from its own `index.html` on a static host.
- [ ] No essential internal resource depends on a Blogger URL or a hardcoded GitHub raw URL.
- [ ] Room visuals and mechanics match the current version.
- [ ] All three mini-apps (music player, UFO catcher and dress-up) work both directly and through their intended room entry points.
- [ ] Existing iframe messaging and audio ownership behave correctly.
- [ ] YouTube playback, fallback, queue, and unavailable-video behavior are checked.
- [ ] Existing saved user data is preserved or can be exported/imported.
- [ ] All navigation and resource paths work from nested pages and any supported subpath deployment.
- [ ] Unsupported Document PiP browsers retain the normal experience.
- [ ] The Blogger version remains available until the new version is accepted.

## 10. Explicit non-goals for the first migration

- No wholesale rewrite of DJ.
- No React/Vue migration just for hosting.
- No duplicate UFO catcher or music-player implementation.
- No paid hosting, database, or mandatory backend.
- No mandatory Tauri/Electron application.
- No promise that any provider's free tier will remain unchanged forever.
- No visual redesign or feature changes mixed into the portability work unless required to fix a host dependency.

## 11. Working principles

- Preserve behavior before refactoring.
- Make small, reviewable changes with clear commits.
- Keep the Blogger implementation available as a rollback/reference.
- Avoid unnecessary abstractions and dependencies.
- Audit before moving or renaming files.
- Test the room and every mini-app after changes to shared paths or integration.
- Treat user-created data as valuable; never casually reset it.
- Prefer portable web standards and static files over provider-specific services.

**Guiding principle:** DJ should belong to the project, not to Blogger, Cloudflare, or any other host. A host should be replaceable without rewriting the application.

---

## 12. Audit log and verified current state

This section is updated as the audit and migration progress. Entries distinguish observations from decisions and completed implementation.

### 2026-12-12 — Initial repository and runtime audit

**Scope inspected**

- Default branch: `main`.
- Planning branch: `docs/hosting-independent-architecture`.
- `docs/REPOSITORY-GUIDE.md`.
- `docs/ROOM-DEPENDENCIES.md`.
- `references/ROOM.html`, including the room/app loading section and core storage/BGM declarations.
- `pages/music-player.html`, including its data base URL and local-storage initialization.
- `pages/ufo-catcher.html`, including its BGM and prize-catalogue loading.
- Confirmed the documented standalone app pages are `pages/music-player.html`, `pages/ufo-catcher.html`, and `pages/dress-up.html`.

**Verified current structure and constraints**

- The room source of truth on `main` is `references/ROOM.html`; there is currently no root `room.html` or `index.html`.
- The room is designed around Blogger page/theme layout assumptions. The Blogger theme source is `references/MAIN.html`.
- The room fetches standalone app HTML and mounts it into dynamically created iframe documents. The apps are separate HTML documents, but their room integration is not independent of the room's lifecycle and message protocol.
- The current app frames use `srcdoc` and are not sandboxed. They inherit the room origin; do not treat the current setup as a security boundary.
- Internal repository data, app HTML and media are referenced through hardcoded `raw.githubusercontent.com/5kGsKoasaU/DJ` URLs in the inspected runtime files.
- The room's current BGM track is also loaded from a GitHub Raw URL.
- The music player uses a hardcoded GitHub Raw data base URL for playlist/catalogue JSON.
- The UFO catcher loads its prize catalogue from GitHub Raw and its BGM from GitHub Raw.
- Browser storage is origin-scoped. A new deployment origin will not automatically inherit Blogger-origin localStorage or other browser storage.

**Known persistence inventory from the existing dependency documentation**

The current dependency guide identifies, among others:

- `danjoshiRoom.v1` — room state.
- `danjoshiMusicLibraryV1` — music library.
- `danjoshiRoom.ufoPrizeAlbum.v1` — UFO prize collection.
- `jpSongUnavailableNotesV1` — unavailable-song notes.
- Separate keys for cached artist/album images and other app preferences/state.

This is not yet a complete storage audit. Before migration, re-check the full current key inventory and trace which page owns each read/write.

**Initial portability blockers**

1. Host-specific Blogger layout assumptions are embedded in the current room document.
2. Internal data, media and app HTML depend on GitHub Raw URLs tied to the repository and branch.
3. The room's app-loading flow assumes it can fetch app HTML and assign it to `iframe.srcdoc`.
4. The app pages and room rely on existing same-origin iframe messaging and shared lifecycle/audio coordination.
5. Existing browser storage will not follow users automatically to a different origin.

**Decisions for the audit**

- Do not edit the live room or mini-app runtime as part of this initial audit.
- Do not change iframe sandboxing, message names/payloads, audio ownership, storage keys or saved-data formats during URL portability work without a separate compatibility plan.
- Keep `main` and the Blogger implementation unchanged while the audit continues on this documentation branch.
- Do not replace every URL mechanically. First classify each URL as an internal project resource, intentional external service, Blogger-only integration, or obsolete/unused reference.
- Treat the findings above as an initial verified subset, not a claim that every URL and storage key has been enumerated.

**Progress**

- [x] Confirm current room and mini-app source locations.
- [x] Inspect initial room/app loading and integration documentation.
- [x] Identify hardcoded GitHub Raw dependencies in the inspected runtime sections.
- [x] Confirm that a root independent entry point does not currently exist.
- [ ] Complete repository-wide resource URL inventory (HTML, CSS, JS, JSON, generated paths and workflows).
- [ ] Complete storage-key inventory and ownership/read-write map.
- [ ] Complete iframe message-name/payload and lifecycle map.
- [ ] Decide and document the portable URL/base-path strategy before implementation.
- [ ] Build and test an independent room prototype.

### Next audit task: complete the resource map

The next pass should enumerate all URL-like references and dynamic resource loads across the room, mini-apps, styles, data, scripts and workflows. Each finding should be classified as:

- **Internal project resource** — should resolve from the deployed application.
- **Intentional external service** — for example YouTube or another provider that supplies a feature.
- **Blogger integration** — only needed by the Blogger-hosted version.
- **Legacy/unused/uncertain** — requires usage tracing before removal.

No runtime changes should be made until this inventory is reviewed.


### 2026-12-12 — Resource map pass 1 (runtime entry points and integrations)

**Scope inspected**

- Full current main source documents: references/ROOM.html, references/ROOM_clean.html, references/MAIN.html, pages/music-player.html, pages/ufo-catcher.html, and pages/dress-up.html.
- Runtime dependency and persistence sections in docs/ROOM-DEPENDENCIES.md.
- Relevant data files: data/playlists/title-romaji.json, JPtop100.json, livestream.json, utbep.json, and data/images/artrepo.json, oshirepo.json, gft.json.
- Existing GitHub Actions workflows under .github/workflows/.

**Verified internal project resources currently pinned to GitHub Raw**

| Consumer | Resource | Current use |
|---|---|---|
| Room | pages/music-player.html, pages/dress-up.html, pages/ufo-catcher.html | Fetches HTML, then assigns the result to iframe srcdoc. |
| Room | data/images/gft.json | UFO prize catalogue; room preloads/uses the data. |
| Room | data/playlists/jp-song-catalog.json | Music-player/room integration catalogue. |
| Room | data/images/artrepo.json, oshirepo.json | Wall-art and standee galleries. |
| Room | data/playlists/livestream.json, utbep.json | Curated livestream configuration and fallback video IDs. |
| Room | assets/audio/bgm/gymnopedieno1satie8bitclassics.m4a, assets/audio/ukulele/uk1.m4a | Room BGM and ukulele audio. |
| UFO catcher | data/images/gft.json | Prize catalogue. |
| UFO catcher | assets/audio/bgm/nocturneop9no2chopin8bitclassics .m4a | Arcade BGM; the filename includes a space before .m4a, URL-encoded as %20. |
| Music player | data/playlists/smule-catalog.json, albums.json, spotifywrapped.json, JPtop100.json, uploader-romaji.json, title-romaji.json, jp-song-unavailable-resolved.json, jp-song-catalog.json | Playlist, album, Wrapped, romanization and archive catalogues loaded through the shared RAW base URL. |

These are runtime dependencies, not merely documentation links. Their present URLs include the repository owner/name and main branch, so a repository rename, branch change, or future move of assets would require coordinated edits. The data files remain in the repository and should be addressed by a portable base-path strategy rather than copied into each app.

**External services and hosted content observed**

| Service / host | Observed role | Classification |
|---|---|---|
| Google Fonts (fonts.googleapis.com, fonts.gstatic.com) | Press Start 2P, Noto Sans JP/Symbols and Blogger theme Jersey 25 fonts. | Intentional external service; optional graceful font fallback should remain. |
| YouTube (youtube.com, youtube-nocookie.com, youtube.com/iframe_api, i.ytimg.com) | Video playback, iframe API, links, playlists and thumbnails. | Intentional external service; core music/video features depend on it. |
| YouTube Data API (googleapis.com/youtube/v3) | Room livestream/channel discovery. | Intentional external API; depends on the configured API key, quota and API restrictions. |
| Twitch (player.twitch.tv, Twitch embed script) | Optional livestream provider/player. | Intentional external service. |
| TheAudioDB | Music-player artist and album image lookup. | Intentional external API. |
| StreamAudio | OPM radio stream. | Intentional external audio service. |
| Blogger image host (blogger.googleusercontent.com) | Art, oshi/standee and UFO prize images in JSON catalogues; Blogger theme imagery. | External hosted media with a Blogger dependency in the content URLs. |
| Blogger platform/resources | Theme template expressions, blog feed, comment/reply infrastructure, platform-provided resources and page-relative navigation. | Blogger integration; keep confined to the Blogger theme/reference path. |
| cdnjs PhotoSwipe 5.4.2 | Image lightbox CSS and scripts in references/MAIN.html. | External theme dependency; not identified as a room runtime dependency. |

**Important portability distinction**

The app HTML/data/audio URLs are hardcoded GitHub Raw references, but some catalogue contents also contain absolute Blogger image URLs. Converting only the JSON fetch paths will not make those images host-independent. Personal art/standee URLs are also user-supplied HTTPS URLs and must remain valid user content rather than being rewritten.

**Observed implementation details relevant to the migration**

- The room creates the app iframes and fetches the app HTML itself; it does not simply navigate to the standalone page URL. A standalone version can use ordinary local page URLs, but the embedded mode still needs a deliberate loading strategy and preserved message/lifecycle contracts.
- Current app frames use srcdoc; the room and app exchange postMessage messages. The wildcard target origin is part of the current implementation and is not being changed during this audit.
- references/ROOM_clean.html is a separate reference copy with overlapping but non-identical content and line structure. It is not the active room source; do not apply edits to it automatically.
- references/MAIN.html is a Blogger theme, not a portable application entry point. Its Blogger template expressions, blog-feed API, comment/reply code, page-relative archive links and Blogger image references are intentionally host-specific.
- The music player requests title-romaji.json; this file exists on main even though it was absent from the earlier repository-guide data-file summary. The repository guide's playlist inventory should be corrected in a later documentation-maintenance pass.
- GitHub Actions workflows use GitHub-hosted actions and run Python/Node checks and data generators. They are development/maintenance automation, not runtime hosting dependencies. No workflow is required for the browser to load the current static pages once generated data is committed.

**Classification summary**

- **Internal project resource:** app HTML, JSON catalogues, room/arcade audio and generated data. These should become deployment-relative resources.
- **Intentional external service:** YouTube, Twitch, Google Fonts, YouTube Data API, TheAudioDB and StreamAudio. Keep these external unless a feature is deliberately retired.
- **Blogger integration:** references/MAIN.html, Blogger theme/feed/comment runtime, Blogger-specific layout assumptions, and Blogger-hosted image URLs in catalogues. Separate the theme integration from the independent app; decide separately whether hosted images are migrated or intentionally retained.
- **Legacy/uncertain:** references/ROOM_clean.html is a reference copy rather than the active source. Its future purpose should be confirmed before removal or synchronization.

**Coverage limits**

This is resource map pass 1, not a claim that every asset URL has been enumerated. The room and app HTML were scanned for URL-like references, dynamic fetches, storage access and iframe operations. A complete asset-content audit still needs to inspect every JSON record for embedded image/media URLs, verify all referenced local files against the tracked tree, and review any remaining scripts/styles/data files not directly fetched in this pass. Search-index results were unavailable, so the pass used direct file retrieval and targeted source inspection.

**Progress update**

- [x] Inspect active room and mini-app HTML for resource-loading patterns.
- [x] Identify current hardcoded GitHub Raw app/data/audio dependencies.
- [x] Identify major third-party runtime services and Blogger-specific theme dependencies.
- [x] Confirm the music player's title-romaji.json dependency exists on main.
- [ ] Complete embedded URL inventory inside all JSON catalogues and verify every referenced asset path.
- [ ] Complete repository-wide scan of remaining scripts, styles, data and workflow configuration.
- [ ] Complete storage-key inventory and ownership/read-write map.
- [ ] Complete iframe message-name/payload and lifecycle map.
- [ ] Decide and document the portable URL/base-path strategy before implementation.


### 2026-12-12 — Resource map pass 2 (URLs embedded in data catalogues)

The major playlist and image catalogues were fetched from main and scanned for absolute HTTPS URLs. These URLs are content values (thumbnails, source video links, album artwork or hosted prize/art images), not internal fetch locations. They must not be indiscriminately rewritten as if they were application files.

| Data file | Observed URL inventory | Portability implication |
|---|---|---|
| data/playlists/albums.json | 57 YouTube thumbnail URLs (i.ytimg.com). | Intentional remote thumbnails. |
| data/playlists/wsilt1.json | 19,985 YouTube thumbnail URLs and 10,878 YouTube URLs. | Source archive content; YouTube remains the media provider. |
| data/playlists/wsilt2.json | 7,111 YouTube thumbnail URLs and 3,822 YouTube URLs. | Source archive content; YouTube remains the media provider. |
| data/playlists/jp-song-catalog.json | 6,719 YouTube thumbnail URLs. | Generated catalogue content; retain as remote thumbnails. |
| data/playlists/spotifywrapped.json | 40 YouTube URLs plus one each from contents.oricon.co.jp, ichef.bbci.co.uk and topmusic.jp. | Mixed external media links; preserve the source URLs unless the content itself is intentionally migrated. |
| data/playlists/smule.json | 204 YouTube thumbnail URLs and 154 YouTube URLs. | Source export content; preserve external video references. |
| data/playlists/smule-metadata.json | 50 Smule URLs. | Intentional Smule source/recording links. |
| data/playlists/smule-catalog.json | 50 YouTube thumbnail URLs and 21 Smule URLs. | Generated catalogue with external thumbnail and recording references. |
| data/images/artrepo.json | 16 Blogger-hosted image URLs. | Current artwork content is hosted on Blogger; a move to another image host is a separate content migration. |
| data/images/oshirepo.json | 2 Blogger-hosted image URLs. | Current standee content is hosted on Blogger. |
| data/images/gft.json | 39 Blogger-hosted image URLs and two YouTube URLs. | Prize catalogue primarily depends on Blogger-hosted images; preserve or deliberately migrate those media files. |

**Interpretation**

- The large wsilt source files and generated JP catalogue contain thousands of YouTube links/thumbnails. These are expected catalogue values, not signs that the application itself is hosted on YouTube.
- The room's JSON fetch URLs and the URLs stored *inside* those JSON files are two separate portability layers. The first layer should become deployment-relative; the second layer should remain external where it points to the original content provider.
- The art, standee and prize catalogues currently depend on Blogger's image CDN. A static-host move can still work while those URLs remain reachable, but the image library would not be fully provider-independent. If that dependency is undesirable, migrate the actual images and update catalogue records as a distinct task.
- User-added art/standee URLs are user data. They should not be mass-rewritten or treated as repository resources.

**Progress update**

- [x] Scan major playlist and image JSON catalogues for embedded absolute HTTPS URLs.
- [x] Separate internal JSON-loading URLs from external URLs stored as catalogue content.
- [ ] Verify local asset references against the full tracked file tree and finish scanning remaining data/scripts.
- [ ] Complete storage-key inventory and ownership/read-write map.
- [ ] Complete iframe message-name/payload and lifecycle map.
- [ ] Decide and document the portable URL/base-path strategy before implementation.


### 2026-12-12 — Architecture wording clarification: mini-apps are peers

The mini-app section previously gave the UFO catcher its own heading and described its two launch contexts separately, then added that the same principle applied to the music player and dress-up page. That presentation could imply that UFO catcher had a distinct hosting architecture.

**Clarification:** all three pages are peer mini-applications. They share the same broad pattern: separate HTML pages that can be opened directly or launched by the room, with app-specific integration for their own features. Their differences belong in a feature/dependency inventory, not in separate top-level architecture rules.

**Documentation changes**
- Replaced the UFO-catcher-centered section with a shared mini-app architecture section.
- Added a concise table of each mini-app's feature-specific responsibilities.
- Made the embedded/standalone verification requirement apply equally to all three.
- Kept UFO-specific prize collection and arcade audio details as feature-level responsibilities, not special hosting rules.

No application code or runtime behavior was changed.


### 2026-12-12 — Persistence audit pass 1 (key ownership and shared state)

Inspected the current `main` versions of `references/ROOM.html`, `pages/music-player.html`, `pages/ufo-catcher.html`, `pages/dress-up.html`, and the persistence section of `docs/ROOM-DEPENDENCIES.md`.

**Verified storage ownership and key families**

| Key / key family | Owner / access pattern | Purpose and migration note |
|---|---|---|
| `danjoshiRoom.v1` | Room | Main room/build state, including layout and room object state. Preserve its current stored shape. |
| `danjoshiRoom.v1.deskNotes`, `danjoshiRoom.v1.deskTasks` | Room | Desk companion notes and task list. Separate keys derived from the room storage prefix. |
| `danjoshiRoom.v1.buildPresets` | Room | Saved build presets. |
| `danjoshiRoom.v1.posterDesigns.v1` | Room | Poster design customization. |
| `danjoshiRoom.v1.artFrameUrl`, `danjoshiRoom.v1.artPersonalUrls` | Room | Selected art-frame image and personal art URLs. |
| `danjoshiRoom.v1.oshiStandeeUrls`, `danjoshiRoom.v1.oshiPersonalUrls` | Room | Standee image selection and personal standee URLs. |
| `danjoshiRoom.v1.mediaVolumes.v1`, `danjoshiRoom.v1.mediaMuted.v1` | Room | Shared media volume and mute preferences. |
| `danjoshiRoom.v1.audioNormalization.v1` | Room | Audio-normalization migration marker. |
| `danjoshiRoom.v1.youtube-channel.*`, `danjoshiRoom.v1.youtube-live.*` | Room | YouTube channel/live lookup cache entries. Dynamic suffixes identify the cached channel/handle. |
| `danjoshiRoom.v1.hourlyChime` | Room | Hourly clock chime preference. |
| `danjoshiRoom.v1.mealCheckins` | Room | Meal check-in state. |
| `danjoshiMusicLibraryV1` | Music player + room bridge | Shared personal music library state. The room reads/writes the same-origin library for integration with room controls. |
| `danjoshiWrappedArtistImagesV1` | Music player | Cached artist images. |
| `danjoshiWrappedAlbumImagesV1` | Music player | Cached album images. |
| `jpSongUnavailableNotesV1` | Music player | Personal notes for unavailable JP-song entries. |
| `danjoshiRoom.ufoPrizeAlbum.v1` | UFO catcher + room | Shared unlocked-prize collection; game updates it and synchronizes with the room. |
| None observed | Dress-up page | The page sends outfit selections to the room; the room owns and persists the applied outfit as part of room state. |

The room source constructs several key names from `danjoshiRoom.v1`; this list records the concrete suffixes observed in the current source. The separate dependency guide also groups them under the `danjoshiRoom.v1.*` family. This is a source-level inventory, not yet a complete audit of every stored field or every read/write path.

**Important shared-state relationships**

- The room and music player share `danjoshiMusicLibraryV1`; this is not two independent copies of a library.
- The room and UFO catcher share `danjoshiRoom.ufoPrizeAlbum.v1`; prize updates are synchronized between the app and room.
- The dress-up page does not independently persist the outfit. It reports the selected outfit and the room stores the applied state.
- The music player's artist/album image caches and unavailable-song notes are player-owned preferences/data.
- The room's related keys are all tied to the same room storage prefix, but several are separate keys rather than fields inside `danjoshiRoom.v1`.

**Migration implications**

1. A new origin will not inherit any of these keys automatically.
2. Export/import should preserve both key names and raw stored values where possible, including separate subkeys and dynamic cache keys.
3. The shared library and prize collection must be migrated once per origin, not duplicated per mini-app.
4. Outfit state should migrate with room state; there is no separate dress-up storage record to move.
5. Treat cache keys as lower priority than user-created state, but do not delete them as part of an unreviewed migration.

**Progress update**

- [x] Identify concrete storage keys and derived room key families in the active room and mini-app source.
- [x] Identify shared persistence between room/music player and room/UFO catcher.
- [x] Confirm the dress-up page delegates persistence to the room.
- [ ] Trace stored object shapes and every read/write path for all keys.
- [ ] Complete repository-wide scan for additional storage mechanisms and dynamic keys.
- [ ] Complete iframe message-name/payload and lifecycle map.
- [ ] Decide and document the portable URL/base-path strategy before implementation.

No runtime code was changed.


### 2026-12-12 — Integration audit pass 1 (message trust and shared-state flow)

Cross-checked the app protocol table in `docs/ROOM-DEPENDENCIES.md` against the active room and mini-app message handlers.

**Verified message-handling pattern**

- The room checks `event.source` against the specific iframe's `contentWindow` before processing messages from each mini-app.
- Music player, dress-up and UFO catcher check that incoming messages originate from `window.parent`.
- The current senders use `postMessage(..., '*')`. The receiver-side source-window checks constrain which window may send, but wildcard target origins are still an explicit part of the current protocol. Do not change origin policy casually while changing iframe loading.
- The room validates outfit IDs against its known outfit catalogue before applying and saving them.
- The room validates prize updates against its own prize catalogue, rejects unknown and duplicate prize URLs, and reconstructs accepted entries from its catalogue rather than trusting arbitrary fields sent by the iframe.
- The UFO catcher validates incoming prize entries against its own master catalogue and merges them into its unlocked collection.
- The room sends the saved outfit after the dress-up page reports readiness.
- The room sends the saved prize collection after the UFO catcher reports readiness; scrapbook-only launch is a separate follow-up message.
- The music player and room both access the shared `danjoshiMusicLibraryV1` key. The room can update likes directly even when the music-player iframe has been closed.

**Lifecycle and standalone implications**

- The app pages already distinguish embedded from standalone operation using `window.parent !== window` for close/navigation and parent messaging.
- Embedded close requests are app-specific (`closeMusicPlayer`, `closeDressUp`, `closeUfo`); a standalone page must not assume a room listener exists.
- Readiness messages are part of the room's open lifecycle. A portable implementation must preserve readiness handling, timeout/failure cleanup and close/reopen behavior.
- The app pages are currently fetched and assigned to `srcdoc` by the room. Directly opening the tracked HTML file is a separate launch path and does not, by itself, prove that the room's embedded loader can be replaced without changing its contracts.

**Protocol audit status**

The message discriminator inventory already exists in `docs/ROOM-DEPENDENCIES.md`. This pass verified representative sender/receiver handlers and trust checks, but it is not yet a complete field-by-field payload specification for every music-player message. In particular, the music playback/room-state messages carry parallel arrays and track metadata whose field alignment must be documented before changing the transport or message schema.

**Progress update**

- [x] Confirm room-side source-window checks for the three mini-apps.
- [x] Confirm app-side parent-window checks for incoming messages.
- [x] Confirm room validation of outfit IDs and prize catalogue membership.
- [x] Confirm room-to-app state restoration after readiness.
- [ ] Document every message payload field and music queue array alignment.
- [ ] Trace complete open/close/failure/timeout lifecycle for each app.
- [ ] Finish local asset reference verification and remaining repository resource scan.
- [ ] Complete storage field-shape/read-write trace.
- [ ] Decide and document the portable URL/base-path strategy before implementation.

No runtime code was changed.
