# Room and mini-app integration

This document records the important runtime contracts shared by `pages/room.html` and the three mini-app pages. It is a maintenance reference, not a step-by-step refactor plan.

## Runtime ownership

- The room owns the world, furniture and placed instances, NPC state, room persistence, shared audio coordination, and app windows.
- The music player owns its library interface, catalogue browsing, queue, and player controls. Room-managed playback is coordinated with the room.
- Dress-up owns the wardrobe interface and sends outfit selections to the room. The room remains authoritative for the NPC's applied outfit.
- UFO catcher owns the game interface and prize scrapbook. Prize progress is synchronized with the room.

The mini-apps are separate HTML documents loaded by the room in iframes. They can also be opened directly. Treat the current app/room relationship as trusted same-origin code, not as a security sandbox.

## Shared room systems

### Furniture and saved room state

Base and extension furniture use the same prop catalogue, instance model, rendering, placement, inventory, and persistence paths. Multiple copies have distinct instance identities. Decorations and attached interfaces may depend on their parent furniture instance.

Saved room data can contain extension prop IDs that are registered later during startup. Preserve unknown saved records until the relevant definitions are available; do not discard them during initial load.

Changes to prop IDs, instance shapes, support-surface rules, or saved-state formats can affect Build Mode, furniture placement, attached decorations, and existing user saves. Treat them as shared data contracts.

### Audio

The room coordinates background music and competing media sources. Individual features may own their player implementation, but they must use the room's shared media ownership and interruption/resume lifecycle.

A media source must release its ownership when it stops, fails, is closed, or is discarded. BGM must not resume over an active media source. The record player, radio, TV, ukulele, music player, and UFO catcher participate in related audio flows; check the affected source's full start/stop/interruption path before changing shared audio code.

### Drawers and interactions

Core room drawers and feature-specific drawers share the room's UI layer and mutual-exclusion rules. Some interfaces are mounted on their furniture rather than in the ordinary drawer layer. The extension feature code also extends the room's world-interaction routing.

Preserve the existing open/close lifecycle, pointer-event rules, and interaction routing when changing one feature. A seemingly local change can affect other props or app launchers.

## Mini-app communication

Room/app messages are an internal interface. When changing a message name or payload, update both sender and receiver and validate the expected fields.

| Direction | Message | Purpose |
|---|---|---|
| Music player → room | `musicReady` | Player initialized. |
| Music player → room | `musicPlay` | Request room-managed playback. |
| Music player → room | `musicStop`, `musicPrevious`, `musicNext`, `musicToggle` | Playback controls. |
| Music player → room | `musicLikeState` | Return like-state information. |
| Music player → room | `closeMusicPlayer` | Request player closure. |
| Room → music player | `musicRoomState` | Current playback and queue state. |
| Room → music player | `musicRefreshLikes`, `musicOpenUploader` | Refresh likes or open an uploader view. |
| Dress-up → room | `dressUpReady`, `dressUpApplyOutfit`, `closeDressUp` | Readiness, outfit request, and close request. |
| Room → dress-up | `dressUpState` | Current room-owned outfit. |
| UFO catcher → room | `ufoReady`, `prizeAlbumUpdated`, `closeUfo` | Readiness, prize update, and close request. |
| Room → UFO catcher | `roomPrizeAlbumSync`, `roomOpenScrapbook` | Prize synchronization and scrapbook request. |

This is a compact list of the main message discriminators, not a complete payload schema. Read both ends of a message before changing its fields. The room should remain authoritative for room-owned outfit and prize state.

## Browser storage

Room and app data is stored in browser localStorage, not in a cloud account.

| Key | Owner / purpose |
|---|---|
| `danjoshiRoom.v1` | Room layout and main saved room state. |
| `danjoshiRoom.v1.*` | Related room tools and feature state. |
| `danjoshiMusicLibraryV1` | Music library and related player state shared with the room. |
| `danjoshiWrappedArtistImagesV1`, `danjoshiWrappedAlbumImagesV1` | Cached music artwork. |
| `jpSongUnavailableNotesV1` | User notes for unavailable Japanese-song entries. |
| `danjoshiRoom.ufoPrizeAlbum.v1` | UFO catcher prize collection shared with the room. |

Do not rename storage keys or change saved object shapes without a compatibility path. The wardrobe's applied outfit is saved by the room.

## Known implementation gaps

- The Smule player has a local-audio playback path, but the current Smule catalogue generator does not emit the fields needed to map the tracked local audio files into that path. The files under `assets/audio/smule/` are not currently active fallback tracks.
- The livestream data contains a browser-visible YouTube Data API key. It cannot be secret while delivered to client-side code; restrict it to the intended referrers and API in Google Cloud and monitor its quota.

These notes describe known contracts and gaps. For a specific bug, inspect the current sender, receiver, and owning runtime code rather than treating this document as a substitute for the implementation.
