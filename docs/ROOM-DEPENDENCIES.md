# ROOM Dependency and Lifecycle Map

> Scope: `references/ROOM.html` and the standalone room and three mini-applications.
>
> This is a room-runtime maintenance map, not a whole-repository inventory or a proposal to split the room into modules. For the complete repository inventory, see [REPOSITORY-GUIDE.md](REPOSITORY-GUIDE.md). It records the current coupling that must be preserved unless a deliberate interface change is made.
>
> Baseline inspected: `main` at `399e470a3b6f3dec80c33790d7fb1749be67ea76` (2026-12-10).

## 1. Runtime shape

`references/ROOM.html` is the historical Blogger room source. The current standalone room runtime and integration host is `pages/room.html`. It owns the world, HUD, persistence, movement, interaction routing, audio coordination, app windows, and the shared state consumed by the extension bundle.

The file has two major JavaScript scopes:

1. The main room runtime, which defines core state and shared functions.
2. A later extension IIFE (labelled section 10), which keeps feature-specific helpers local but closes over selected core bindings and deliberately extends core behaviour.

The extension IIFE is **not an independent module**. Its local scope prevents its helpers from leaking globally; it does not remove its dependencies on core variables, functions, DOM nodes, or lifecycle hooks.

The standalone app HTML files are loaded through direct same-origin iframe navigation. Each has its own document and relative resource base; they are not injected through `srcdoc`. The pages still share the room's origin, so treat them as trusted first-party code rather than security-isolated third-party applications.

## 2. High-level dependency map

| Subsystem | Owns / coordinates | Depends on | Coupling and change risk |
|---|---|---|---|
| Room world and NPC | World layout, NPC position/state, movement and room loop | Stage/camera geometry, interaction routing, room state, timers | High: many features reposition or pause the NPC and room loop |
| Furniture catalogue and instances | Prop definitions, instance records, rendering and placement | Shared prop lookup, world layers, placement resolver, support surfaces, persistence | High: extensions register props into the same room model |
| Build mode and inventory | Dragging, placement, inventory, discard, undo/redo | Prop catalogue, instance state, camera transforms, support surfaces, save/restore | Very high: spans most furniture and placement rules |
| Persistence | Browser-local room state and migrations | Prop IDs, prop instances, extension state, inventory and versioned keys | Very high: load order and migrations must preserve data unknown to the core catalogue at initial load |
| Audio engine | BGM, shared media ownership, fades, pause/resume/discard hooks | Audio preferences, source-specific players, app lifecycle | Very high: ownership state and actual media playback must remain synchronized |
| NPC dialogue | Dialogue data and presentation/timing | NPC interaction state, room UI, feature callbacks | Medium: content can be separated, but the dialogue engine is coupled to NPC/UI lifecycle |
| Core drawers | Build/options and core panel lifecycle | Room UI layer, interaction state, mutual-exclusion rules | High: extension drawers are coordinated through hooks rather than a single common registry |
| Extension bundle | Pets, additional props, sleep, art, alarm, coffee, clock and feature drawers | Core state, prop catalogue, save function, NPC, audio hooks, interaction resolver, room UI | Very high: lexical closure plus runtime registration/overrides |
| Standalone app registry | Shared open/close/frame/request mechanics | Overlay/viewport DOM, app-specific hooks | High: common mechanics are shared, but each app supplies lifecycle and loading policy |
| Music player integration | Music player frame, room video window and room playback coordination | Record-player instance, audio settings, media ownership, queue/player messages | Very high: app UI and in-room media playback are distinct but coordinated |
| UFO catcher integration | Arcade frame, prize catalogue and prize synchronization | Audio interruption/resumption, prize persistence, readiness handshake | High |
| Wardrobe integration | Dress-up frame and outfit synchronization | NPC outfit state/catalogue, room lifecycle, readiness handshake | High |

## 3. Furniture, placement and persistence contract

The furniture system is shared across base and extension props. Do not treat the extension catalogue as a separate inventory or rendering system.

Important relationships:

- Prop definitions are resolved through shared catalogue/lookup structures. Extension props must become visible to the same placement, rendering and inventory paths as base props.
- Placed furniture is represented by instance records as well as prop IDs. Instance identity matters for multiple copies and for interfaces attached to a particular furniture instance.
- Placement depends on prop kind, world bounds, support surfaces and the placement resolver. A prop's visual position alone does not describe its full placement behaviour.
- Variant metadata is optional. Persistence, instance normalization, rendering and Build Mode must use the shared variant helpers rather than reading `prop.variants.length` directly. Props with `preserveColors: true` use fixed-color artwork: they retain their authored SVG colors, expose no variant swatches and normalize saved variants to `0`. Props without a `variants` array and without `preserveColors` retain the generic hue-filter variants.
- Decorations can be attached to furniture/support surfaces and must be considered when moving, replacing or discarding their parent.
- Build mode interacts with persistence, inventory, undo/redo, drag state, NPC sleeping/furniture relationships and attached interfaces.
- The room preserves raw saved prop-instance records during load because extension props may be registered later in startup. The extension bundle then contributes additional definitions and reconciles the shared state.

**Change rule:** do not independently extract or rewrite the prop catalogue, placement resolver, inventory, build-mode history or save migration until their shared lifecycle and startup ordering are covered by regression tests.

## 4. Audio ownership contract

The room owns BGM and the shared media arbitration layer. Individual media sources retain their own playback implementation.

The shared coordinator includes:

- `backgroundMediaSlots`: active media ownership.
- Stop, resume and discard hook registries keyed by media source.
- `claimBackgroundMedia()` and related request/release paths.
- BGM fade-out and conditional resume behaviour.
- Interruption state for app/focus flows.
- Shared volume and mute preferences, including migration from older settings.

The extension bundle registers sources such as radio and ukulele with the coordinator. The standalone music player is also connected to room-level volume and media coordination.

**Invariant:** only the active media owner(s) permitted by the room's arbitration rules should play alongside the BGM. A source must release or discard its ownership consistently when it stops, fails, is interrupted, or its owning app closes.

**Change rule:** do not consolidate or rename audio state based on a single variable's apparent purpose. Trace every claim/release, stop/resume/discard hook, BGM transition and app-close path first.

## 5. Drawer and interaction lifecycle

There are two cooperating drawer layers:

- Core room drawers and their open/close rules.
- Extension feature drawers, created and managed within the extension bundle.

The extension layer connects to core drawer behaviour through shared hooks (including the close-extra-drawers integration). Some UI is deliberately mounted elsewhere: for example, the television screen is attached to the television prop rather than behaving as an ordinary side drawer.

The extension bundle also wraps the core world-target activation function to add feature-specific interactions while preserving the base resolver.

**Change rule:** preserve mutual exclusion, DOM mounting location, and the base activation call-through. Do not merge drawer systems or replace the interaction resolver without tests for all affected panels and prop interactions.

## 6. Standalone app integration contract

### Shared foundation

The room's app registry (`registerRoomApp()`) and frame/window helpers centralize common mechanics:

- Prevent duplicate opens and check whether the app can open.
- Run app-specific preparation.
- Create and mount an iframe.
- Manage open/close state and request identity.
- Remove the frame and clear its viewport on close.
- Invoke app-specific lifecycle hooks.

App-specific hooks are intentional where their policies differ. Do not force all apps into one identical audio or loading sequence.

### App responsibilities

| App | Room-side responsibilities | App-side communication |
|---|---|---|
| UFO catcher (`pages/ufo-catcher.html`) | Fetch and validate HTML, manage abort/readiness timeout and fallback, load prize catalogue, interrupt/resume room audio, synchronize prize progress | Sends readiness and prize/progress messages; receives room prize/state messages |
| Wardrobe (`pages/dress-up.html`) | Manage frame/readiness, apply validated outfit selections to room NPC state, coordinate open/close lifecycle | Sends readiness and outfit selection messages; receives initial/current outfit state |
| Music player (`pages/music-player.html`) | Fetch/load frame, manage readiness and teardown, connect room playback window/player, apply shared volume, receive player/queue state | Sends readiness and playback/control requests; receives room playback state and refresh messages |

### Security and message handling

- The room checks the sending frame's `contentWindow` for app messages. App pages also check that incoming messages originate from `window.parent`.
- Some message handlers additionally validate identifiers against room-owned catalogues. Keep those checks; the room should remain authoritative for room-owned outfit and prize IDs.
- Payload validation is not equally strict across all message types. When touching messaging, validate the message discriminator, expected field types, array bounds and identifiers before using values.
- Messages use wildcard target origins in places. This is not, by itself, proof of an exploit in the current same-origin `srcdoc` arrangement, but it is a loose contract.
- The iframes created by the shared frame helper are not assigned a `sandbox` attribute. The fetched `srcdoc` applications inherit the embedding room's origin and can access same-origin capabilities. The comments describing the UFO catcher as an “isolated iframe” are inaccurate if interpreted as a security boundary.

**Security decision required before changing iframe attributes:** decide whether the apps remain trusted same-origin code or become genuinely sandboxed. A sandbox change may affect localStorage, DOM access and messaging. It requires an explicit app/room API and persistence migration plan; do not add `sandbox` as a one-line hardening patch.

## 7. Startup and ordering constraints

The following ordering relationships are significant:

1. Core room state and base prop structures must exist before runtime features use them.
2. Saved state must be loaded in a way that tolerates extension prop IDs that are registered later.
3. The extension bundle must register its props and feature behaviour before the room is treated as fully initialized for those features.
4. Shared audio coordinator functions and registries must exist before extension media sources register their hooks.
5. Core drawer and interaction functions must exist before the extension bundle wraps or hooks them.
6. Standalone app launchers depend on their overlay/viewport DOM and on the shared app registry being initialized.
7. App readiness timeouts and fetch aborts must be cleared during failure and close paths so stale responses cannot revive closed apps.

These are observed architectural dependencies, not a recommendation to preserve every current line order forever. If startup is reorganized, replace implicit ordering with explicit initialization contracts first.

## 8. Safe-change checklist

Before changing a shared subsystem:

- [ ] Identify all core and extension consumers, including closures and function wrappers.
- [ ] Identify persisted keys, saved object shapes and migration behaviour.
- [ ] Check whether IDs are shared across catalogue, inventory, placed instances and UI.
- [ ] Trace open, close, failure, timeout, abort, interruption and resume paths.
- [ ] Preserve app message discriminators and validate payload fields.
- [ ] Add or update browser regression tests for the affected behaviour.
- [ ] Run existing Python/data tests, JSON validation and JavaScript syntax checks.
- [ ] Verify the deployed Blogger page separately; repository checks do not prove browser behaviour.

## 9. Known test coverage gap

The existing repository checks cover Python data-generation tests, generated-data consistency, JSON validity and JavaScript syntax. They do not exercise the room's browser interactions.

The first browser regression suite should cover at least:

1. Load a saved room containing base and extension props.
2. Place, drag, rotate/variant-change where supported, and remove furniture.
3. Place objects on valid support surfaces and reject invalid surface attachment.
4. Build-mode undo/redo and inventory/discard behaviour.
5. NPC interaction and dialogue lifecycle.
6. BGM/media arbitration, interruption, failure and resume.
7. Open/close each standalone app, including failed fetch, readiness timeout and rapid close/reopen.
8. Save and restore app-related state such as outfit and prize progress.
9. Record-player instance movement while its attached video window is open.
10. Responsive layout checks for desktop and mobile viewports.

## 10. Where the room integrations live

The three app documents are real tracked files, not room modules:

| App document | App-side responsibilities | Important external data / storage |
|---|---|---|
| `pages/music-player.html` | Music library UI, playlist/archive browsing, queue and player controls, local library and recent-play state | Reads catalogues from `data/playlists/`; keeps personal library/preferences and unavailable-video notes in browser localStorage. |
| `pages/dress-up.html` | Wardrobe UI and outfit selection | Exchanges outfit state with the room; the room remains authoritative for the NPC's applied outfit. |
| `pages/ufo-catcher.html` | Arcade game, prize collection and scrapbook | Reads `data/images/gft.json`; persists unlocked prizes in browser localStorage and synchronizes them with the room. |

The standalone room source is `pages/room.html`; `references/ROOM.html` is retained as the historical Blogger source. The app pages are loaded by direct iframe navigation from the room and retain their own HTML, CSS and JavaScript. Their responsibilities therefore belong in this dependency map, but they are not entries in the proposed `room-*.js` extraction plan.

For the full inventory of root folders, source/reference HTML, app pages, data files, media, scripts, tests and workflows, see [REPOSITORY-GUIDE.md](REPOSITORY-GUIDE.md).

## 11. External URL maintenance note

The UFO catcher BGM reference was normalized to the canonical `5kGsKoasaU/DJ` repository in commit `399e470a3b6f3dec80c33790d7fb1749be67ea76`. Keep the canonical owner consistent when adding or moving repository-hosted assets.


## 12. App message protocol

The following discriminators are present in the current room/app source. Treat them as a shared interface: update both sender and receiver when changing a message name or payload.

| Direction | Message discriminator | Purpose |
|---|---|---|
| Music player → room | `musicReady` | Player has initialized and can receive room state. |
| Music player → room | `musicPlay` | Request room-managed playback for a queue, including track metadata and source information. |
| Music player → room | `musicStop`, `musicPrevious`, `musicNext`, `musicToggle` | Playback controls for the room-owned player. |
| Music player → room | `musicLikeState` | Return like-state information requested by the room. |
| Music player → room | `closeMusicPlayer` | Request player-window closure. |
| Room → music player | `musicRoomState` | Send current playback status, queue and track metadata. |
| Room → music player | `musicRefreshLikes` | Ask the player to refresh a like state after a change. |
| Room → music player | `musicOpenUploader` | Navigate the player to an uploader/channel view. |
| Dress-up → room | `dressUpReady` | Wardrobe has initialized and reports its current outfit. |
| Dress-up → room | `dressUpApplyOutfit` | Request an outfit change. |
| Dress-up → room | `closeDressUp` | Request wardrobe closure. |
| Room → dress-up | `dressUpState` | Send the room-owned current outfit. |
| UFO catcher → room | `ufoReady` | Report game readiness and prize-catalogue status. |
| UFO catcher → room | `prizeAlbumUpdated` | Send the updated unlocked-prize collection. |
| UFO catcher → room | `closeUfo` | Request game closure. |
| Room → UFO catcher | `roomPrizeAlbumSync` | Synchronize the room-owned prize collection. |
| Room → UFO catcher | `roomOpenScrapbook` | Open the scrapbook-only view. |

This table is an observed protocol inventory, not a substitute for reading the payload construction and validation at both ends. Some additional music-player messages are exchanged for like-state queries; preserve those handlers when changing the player library integration.

## 13. Browser persistence ownership

The room and apps use browser `localStorage`; these values are local to the browser profile/origin and are not a cloud account database.

| Key / key family | Owner | Purpose |
|---|---|---|
| `danjoshiRoom.v1` | Room | Main saved room state, including room layout and NPC state. |
| `danjoshiRoom.v1.*` | Room | Related persisted tools and feature state, including desk notes/tasks, build presets, art/standee selections, audio preferences, poster designs, hourly chime and meal check-ins. |
| `danjoshiMusicLibraryV1` | Music player + room bridge | Personal music library/likes/playlists/recents; the room reads and updates the same-origin library state. |
| `danjoshiWrappedArtistImagesV1` | Music player | Cached artist images. |
| `danjoshiWrappedAlbumImagesV1` | Music player | Cached album images. |
| `jpSongUnavailableNotesV1` | Music player | Personal notes attached to unavailable-song entries; separate from public repository metadata. |
| `danjoshiRoom.ufoPrizeAlbum.v1` | UFO catcher + room | Unlocked prize collection synchronized between the game and room. |

Do not rename a key or change its stored shape as part of a refactor without a compatibility migration. The wardrobe page itself does not write localStorage; the room owns and persists the applied outfit state.



## 14. Local-audio playback path and current gap

The music player can pass per-track `source`, `audioUrl` and `audioImage` values to the room in its `musicPlay` message. The room's record-player integration uses native `Audio` playback only when the current source is exactly `smule-audio`; other sources follow the YouTube-player path. This branch participates in the same record-player media ownership, volume and interruption lifecycle.

However, the current Smule data pipeline does not complete that contract:

- `pages/music-player.html` reads `audioUrl` and `source` from each Smule catalogue entry and forwards them.
- `scripts/generate_smule_catalog.py` currently emits neither `audioUrl` nor `source`.
- `data/playlists/smule-metadata.json` and `data/playlists/SMULE-METADATA.md` do not currently define a local-audio field.
- The four tracked files under `assets/audio/smule/` therefore have no active catalogue mapping and are not selected by the existing Smule playback path.

**Audit status:** local audio playback infrastructure exists, but the repository assets are not wired into it. Do not treat the files as active fallback audio until the metadata schema, generator output and Smule player source selection are updated together and tested.



## 15. Livestream API key exposure

`data/playlists/livestream.json` contains a populated Google YouTube Data API key, which the room reads in browser code for YouTube channel/live-stream lookups. This key is necessarily visible to visitors because it is delivered to the browser and the repository is public.

**Required configuration:** verify the key in Google Cloud Console is restricted by HTTP referrer to the published Blogger site(s) and restricted to the YouTube Data API services actually used. Apply appropriate quota limits and monitor usage. Do not place a server-side secret or an unrestricted key in this public JSON file. The repository source cannot verify the cloud-side restriction settings.

