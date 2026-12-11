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

## 4. Mini-applications and UFO catcher

Keep the UFO catcher as one implementation. Do not copy its game logic into `room.html` or create a second independent copy just for standalone mode.

It should support two contexts:

1. **Opened from the room:** retain the existing room integration, including the message protocol, shared progress/state expectations, and audio coordination.
2. **Opened directly:** work as a standalone page with sensible behavior when no parent room exists.

Before changing its integration, inspect and document the current iframe lifecycle, `postMessage` message names and payloads, origin checks, close behavior, prize persistence, scrapbook behavior, and audio ownership. Preserve existing contracts unless a specific defect requires a change.

Apply the same principle to the music player and dress-up page: reuse their current implementations and shared data rather than duplicating them.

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
   - Verify UFO catcher both embedded and directly opened.
   - Verify music player and dress-up pages directly and through their existing room entry points.
   - Preserve messaging and audio coordination.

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
- [ ] UFO catcher works both embedded and standalone.
- [ ] Music player and dress-up work both directly and through their intended entry points.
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
