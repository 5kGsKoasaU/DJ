# Room Module Architecture

> Target structure for the gradual migration of `references/ROOM.html`.
>
> The current HTML file remains the source of truth until each extracted module is integrated and checked. This document describes the intended boundaries; it does not claim the modules already exist. This is specifically a plan for decomposing the room runtime, not an inventory of every application in the repository. See [REPOSITORY-GUIDE.md](REPOSITORY-GUIDE.md) for the repository-wide map and [ROOM-DEPENDENCIES.md](ROOM-DEPENDENCIES.md) for the live room/app integration contracts.

## Target files

| File | Responsibility | Owns |
|---|---|---|
| `pages/pages/room.html` | HTML structure and application startup | Room DOM, app hosts, stylesheet/script loading, ordered initialization |
| `room.css` | All room styling | Base layout, room/world visuals, HUD, drawers, feature styles, responsive rules and final overrides |
| `room-core.js` | State, rendering, movement and interactions | Shared state, persistence, prop registry/rendering, NPC movement/dialogue, camera, common interaction and drawer primitives |
| `room-audio.js` | Audio engine and media arbitration | BGM, shared media ownership, volume/mute preferences, source registration, stop/resume/discard coordination |
| `room-build.js` | Build Mode and furniture placement | Placement/edit gestures, support-surface rules, inventory, discard, undo/redo and build UI |
| `room-pets.js` | Pet simulation and care | Pet state, movement/needs, care interactions, pet rendering and pet-specific UI |
| `room-features.js` | Radio, TV, Pomodoro, coffee and other features | Feature-specific props, panels, clocks, sleep/focus tools, art/posters/standees, ukulele and app integrations |

The names above are the intended public filenames. Their final repository location and Blogger loading URLs must be settled before HTML is switched over; do not silently rename or move the existing `references/ROOM.html` source.

## Existing standalone applications (outside the proposed room module set)

The repository also contains three independent HTML application documents:

| Existing file | Responsibility | Relationship to the room |
|---|---|---|
| `pages/music-player.html` | Music library, catalogues, playlists, queue and playback interface | Loaded by the room in an app frame; communicates playback and player state through the room/app message protocol. |
| `pages/dress-up.html` | NPC wardrobe and outfit selection | Loaded by the room; sends outfit choices and receives the current outfit state. |
| `pages/ufo-catcher.html` | UFO catcher game and prize scrapbook | Loaded by the room; synchronizes prize progress and audio lifecycle with the host. |

These pages are not omitted from the repository architecture. They are deliberately outside the `room-*.js` extraction plan because each is a separate HTML document with its own UI/runtime. Their detailed handshake, ownership and lifecycle dependencies belong in `ROOM-DEPENDENCIES.md`.

## Current source map

The current `references/ROOM.html` is one HTML document with one large JavaScript runtime closure and a later extension closure. The extension closure has private local helpers, but it is not an independent module: it closes over core variables and hooks.

Approximate section mapping in the current file:

| Current section | Main contents | Target |
|---|---|---|
| 1. Room configuration | World constants, base furniture catalogue, room geometry | `room-core.js` (catalogue and world definitions) |
| 2. Dialogue content | Dialogue data | `room-core.js` |
| 3. Layout persistence and prop rendering | Saved layout, prop instances, rendering, placement helpers | Split between `room-core.js` (state/render/registry) and `room-build.js` (placement/editing) |
| 4. Audio engine | BGM and shared media ownership | `room-audio.js` |
| 5. NPC movement, ambient behavior and dialogue | NPC state, movement loop, ambient behaviour and dialogue engine | `room-core.js` |
| 6. Camera, viewport and navigation | Camera, zoom, pan, responsive scene positioning | `room-core.js` |
| 7. Build Mode and Options UI | Furniture editing, inventory, placement UI and build actions | `room-build.js`; shared drawer primitives remain in `room-core.js` |
| 8. Pomodoro and desk tools / app integration | Desk tools, app window foundation, music player and UFO catcher integration | Split between `room-features.js` and shared app lifecycle in `room-core.js`; audio calls go through `room-audio.js` |
| 9. Responsive layout and application startup | UI sizing, animation loop and startup | `room-core.js` initialization, invoked by `pages/pages/room.html` |
| 10. Extension bundle | Additional props, pets, art, sleep, Pomodoro clock, hourly chime, coffee and meal check-ins | Split between `room-pets.js`, `room-features.js`, `room-audio.js`, and shared prop registration in `room-core.js` |

This is a responsibility map, not a line-by-line extraction recipe. Several current sections contain more than one responsibility and must be split by ownership rather than copied wholesale.

## Module contracts

### Core is the shared foundation

Core should expose a small, deliberate room API for other modules. It should own shared state and common primitives, but should not become a dumping ground for feature-specific implementations.

Other modules must not reach into arbitrary core locals. Shared capabilities should be exposed through named APIs such as prop registration, state access, rendering, interaction hooks and lifecycle registration. Exact API names will be designed during extraction after all consumers are traced.

### Audio is the sole media coordinator

Feature modules may create or control their own source players, but they must use the audio module for shared ownership, BGM transitions, volume preferences and stop/resume/discard hooks. No feature should independently reimplement media arbitration.

### Build owns editing, not the whole furniture renderer

Core owns the canonical prop registry, instance model and rendering primitives. Build owns editing workflows: drag/resize/place, support-surface resolution, inventory, discard and undo/redo. This keeps normal room rendering independent from Build Mode.

### Pets own pet behaviour

Pet-specific state transitions, movement/needs, care interactions and pet presentation belong in the pet module. Core supplies shared world timing, rendering hooks and interaction registration; Build Mode must be able to suppress pet interaction without owning pet simulation.

### Features register through shared contracts

Radio, TV, Pomodoro, coffee and other feature systems register their props, UI and interactions with core, and use audio for media ownership. A feature must not patch unrelated modules by relying on private lexical variables or by replacing a shared function without an explicit hook.

## Important ordering and compatibility constraints

- Keep the existing room behaviour and visuals unchanged during extraction.
- Preserve the current Blogger-hosted page workflow. Do not introduce GitHub Pages, a bundler, or a build step as an assumption.
- Determine and test the correct public asset URLs and MIME behaviour for external CSS/JS before switching `pages/pages/room.html` to external files.
- Preserve CSS cascade order. The current main stylesheet is in the document head, while final feature overrides are deliberately after the runtime script. Runtime-injected styles may sit between them. Combining or relocating these styles can change which rules win.
- Preserve the current JavaScript initialization order until explicit module initialization contracts replace it.
- Preserve saved-storage keys and object shapes. Data migrations must be deliberate and backward compatible.
- Preserve record-player iframe attachment, active media ownership, NPC/pet interactions, furniture instance identity and app message protocols.
- Do not add iframe sandbox attributes or otherwise change app security/origin behaviour as part of this structural refactor.

## Migration sequence

1. **Baseline and dependency audit** — record the current source, identify all shared lexical dependencies, startup order, dynamically injected styles and external asset-loading constraints.
2. **Extract CSS** — move styles without changing their order in the cascade; compare computed/structural output where browser testing is available.
3. **Define the module API** — introduce explicit registration and initialization contracts while the current runtime is still intact.
4. **Extract audio** — it has a clear responsibility but high coupling; trace every source registration, claim/release and interruption path before moving it.
5. **Extract Build Mode** — keep prop definitions/rendering in core and move only editing/placement workflows.
6. **Extract pets and features** — move each system behind explicit core/audio hooks; do not move the entire extension closure as one block.
7. **Reduce `pages/pages/room.html`** — leave markup and ordered application startup only, then verify the Blogger page against the original.
8. **Retire the old monolith only after parity** — keep a tagged/committed rollback point and retain the clean reference file.

## Verification gate for every extraction

- JavaScript parses successfully; all script files are checked, not just the former inline script.
- Existing Python/data tests and JSON validation pass.
- No duplicate IDs, missing selectors, missing module registrations or circular initialization dependencies are introduced.
- Storage keys and saved data shapes remain unchanged.
- Browser checks cover desktop and mobile layout, saved-room loading, Build Mode, pets, NPCs, BGM/media arbitration, record-player playback, and every standalone app open/close path.
- The live Blogger page is checked separately. A successful repository commit or syntax check alone is not proof of browser parity.

## Current status

- [x] Target file responsibilities agreed.
- [x] Initial source map and high-risk boundaries documented.
- [ ] Baseline dependency and asset-loading audit completed.
- [ ] CSS extracted with cascade order preserved.
- [ ] Shared module API implemented.
- [ ] JavaScript modules extracted and browser parity verified.
