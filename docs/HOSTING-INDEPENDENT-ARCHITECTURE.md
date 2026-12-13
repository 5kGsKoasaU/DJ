# DJ Hosting-Independent Migration Plan

**Status:** Active planning reference; implementation has not started.  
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
| `references/ROOM.html` | Current room source of truth and host for mini-apps | Keep intact as the Blogger-compatible fallback while creating and validating the independent room. |
| `references/MAIN.html` | Blogger theme/template source | Blogger-specific; not part of the portable app. |
| `references/ROOM_clean.html` | Cleaner historical/reference room copy | Compare when useful; do not assume it is newer or safer than the current source. |
| `pages/music-player.html` | Music library and player | Reuse the same page; make direct opening and room-hosted opening both work. |
| `pages/ufo-catcher.html` | UFO catcher and prize scrapbook | Reuse one implementation; support both embedded and direct operation. |
| `pages/dress-up.html` | Wardrobe/outfit editor | Reuse the same page; support both direct and room-hosted operation. |
| `data/` | JSON catalogues and source data | Keep data local to the project with stable relative paths. |
| `assets/` | Audio and other static assets | Keep assets local to the project with stable relative paths. |
| `scripts/`, `tests/`, `.github/workflows/` | Data generation and repository checks | Keep development/maintenance tooling separate from browser runtime. |

There is currently no root `index.html`, no root `room.html`, and no extracted room CSS/JS module set on the default branch. The room-module plan in `ROOM-MODULE-ARCHITECTURE.md` is a separate refactor; it is not a prerequisite for making a portable copy of the room.

## 3. Target layout

This is the intended application layout, not a command to move existing files immediately:

```text
DJ/
├── index.html                  # Application entrance
├── room.html                   # Independent room page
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

`index.html` is the front door. It should be a small, clear landing page with a way to enter the room and open the mini-apps. It must not contain a second implementation of any app.

### Independent room

Create `room.html` from the current room source only after the dependency audit. It must render without Blogger's theme, widgets, page wrappers, or parent-page layout assumptions. The original `references/ROOM.html` remains untouched during the initial port.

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
| Navigation | Root `index.html` → `room.html` and the existing `pages/*.html` mini-apps. |
| UFO catcher | One implementation; embedded and standalone modes. |
| Music player and dress-up | Same principle: one implementation, direct and room-hosted modes. |
| Room modules | Keep the separate gradual module-extraction plan. Do not combine a large room rewrite with the first portability milestone. |
| Saved data | Preserve keys and formats where possible; plan export/import because a new domain has a separate browser storage origin. |
| Document Picture-in-Picture | Optional later experiment, not required for the portable app. |
| Tauri / desktop packaging | Deferred; not part of the first migration. |

## 5. Work plan and completion gates

Work in order. A later phase should not conceal an unresolved dependency from an earlier phase.

### Phase 0 — Establish the baseline

- [ ] Record the exact current default-branch commit used as the migration baseline.
- [ ] Confirm `references/ROOM.html` remains the current source of truth.
- [ ] Record known room regressions/quirks and current mini-app behaviour.
- [ ] Identify a rollback commit before creating the independent copy.
- [ ] Keep this document and the repository guide aligned with actual implementation status.

**Exit gate:** We can identify exactly which source version is being ported and how to roll back.

### Phase 1 — Audit portability dependencies (next task)

Audit before changing runtime code. Inspect the room and all three mini-apps.

- [ ] Find every internal `https://raw.githubusercontent.com/...` and `github.com/.../raw/...` reference.
- [ ] Find every absolute Blogger URL, Blogger-specific DOM selector, widget/feed/comment dependency, template expression, and assumption about the parent page.
- [ ] Find every relative URL and determine which document it resolves against.
- [ ] Find all CSS `url(...)`, JavaScript `fetch()`, image/audio/video sources, iframe sources, font imports, and dynamically constructed URLs.
- [ ] Inventory every `postMessage` message name, payload, sender/receiver, and origin check between room and mini-apps.
- [ ] Inventory iframe creation, load/ready handshakes, open/close/unload behaviour, and media ownership.
- [ ] Inventory localStorage/sessionStorage/IndexedDB keys, data shapes, and which page owns each key.
- [ ] Identify browser features and external services that are optional versus essential.
- [ ] Classify each finding as: Blogger-coupled, GitHub-host-coupled, external-service dependency, portable already, or unknown/needs test.

**Audit output:** Add a concise dependency table to this document or a linked audit file. Include file, exact code location/identifier, current behaviour, portability risk, proposed treatment, and verification method. Do not replace URLs until their intended path and base are understood.

#### Preliminary scan — 2026-12-13 (not a complete audit)

A first source scan of the current room and three app pages found:

| File | Initial finding | Portability implication |
|---|---|---|
| `references/ROOM.html` | Contains 12 hardcoded raw-GitHub URL references, including the music-player and dress-up HTML, UFO-catcher HTML, JSON catalogues and audio. The room fetches some app HTML and mounts it through an iframe `srcdoc` flow. | The room currently treats GitHub's raw-content service as part of its runtime. Convert project-owned resources to app-relative URLs only after tracing how fetched HTML is rewritten/mounted and how its nested resources resolve. |
| `pages/music-player.html` | Contains 2 hardcoded raw-GitHub references: its playlist/catalogue base and the local Smule audio fallback URL. It sends room messages only when `parent !== window`. | Direct opening has a basic no-parent guard, but data/audio loading remains GitHub-host-coupled. Check nested-page path handling and whether every room handshake has a timeout/fallback. |
| `pages/ufo-catcher.html` | Contains 2 hardcoded raw-GitHub references: its prize catalogue and UFO BGM asset. It guards parent messaging and has a standalone navigation path. | Its direct mode is partly anticipated already; project data and audio still depend on raw GitHub URLs. Verify game boot and scrapbook behaviour without a parent. |
| `pages/dress-up.html` | No raw-GitHub URL or browser-storage call found in the initial scan. It sends readiness/outfit messages only when embedded. | It appears simplest to open directly, but its asset references and standalone UX still need a full check. |

The initial scan also found `postMessage` use in all four runtime documents and localStorage use in the room, music player, and UFO catcher. This is only a first-pass count, not a complete message-contract or storage-key inventory. Exact message names/payloads, all storage keys/schemas, dynamic URL construction, CSS URLs, and third-party service dependencies remain to be documented.

**Current Phase 1 status:** in progress. No runtime URLs or application code have been changed as part of this scan.

**Exit gate:** Every essential runtime dependency has an owner, a portability treatment, and a way to verify it.

### Phase 2 — Create the independent room copy

- [ ] Copy the verified current room source to root `room.html`; do not move or delete the Blogger source.
- [ ] Remove only the Blogger wrapper/host assumptions proven unnecessary for the standalone page.
- [ ] Keep existing room state, furniture, camera, NPC, pets, Build Mode, audio, and app behaviour intact.
- [ ] Preserve initialization order, CSS cascade order, storage keys, message contracts, and media arbitration.
- [ ] Do not extract `room-core.js` or other modules as part of this copy unless a specific dependency makes it unavoidable.

**Exit gate:** The independent room opens locally through a static server and passes the baseline room interaction checks without relying on Blogger.

### Phase 3 — Make resource paths portable

- [ ] Replace internal hardcoded GitHub raw URLs with project-relative URLs where appropriate.
- [ ] Use one consistent path strategy that works from root and nested pages.
- [ ] Check paths from `room.html` and from every file under `pages/`; relative paths resolve from the requesting document, not from the repository root.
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

### Phase 5 — Add the application entrance

- [ ] Add root `index.html` with links to the room and mini-apps.
- [ ] Decide whether the landing page is a simple menu or enters the room immediately; do not make this decision by silently redirecting users.
- [ ] Check navigation from root, room, and nested app pages.
- [ ] Ensure refresh, back/forward navigation, and opening an app in a new tab behave sensibly.

**Exit gate:** A visitor can enter DJ from `index.html` and reach each app without Blogger.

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

- [ ] Root `index.html` opens the application on a static host.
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
