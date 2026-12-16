# Room and mini-app contracts

This is a short reference for the shared behaviour between `pages/room.html` and its three mini-apps. Check the current sender and receiver in source before changing a contract; this note is not a complete schema.

## Ownership

- **Room:** world, furniture instances, NPC state, room persistence, shared audio arbitration, and app windows.
- **Music player:** library, catalogue browsing, queue, and player controls. Room-managed playback is coordinated with the room.
- **Dress-up:** wardrobe UI and outfit requests. The room owns the applied NPC outfit.
- **UFO catcher:** game and prize scrapbook. Prize progress is synchronized with the room.

The apps are separate same-origin HTML documents loaded in iframes. They can also be opened directly; the iframe relationship is not a security sandbox.

## Shared contracts

**Furniture and saves**
- Furniture definitions, placed instances, attached interfaces, Build Mode, inventory, and persistence share data structures.
- Saved data may contain extension prop IDs that are registered later during startup. Preserve unknown records until those definitions are available.
- Changes to prop IDs, instance shapes, support-surface rules, or saved formats can affect existing saves and multiple room systems.

**Audio**
- The room coordinates BGM and competing media sources.
- A media source must release its shared ownership when it stops, fails, closes, or is discarded.
- BGM must not resume over an active media source. Check the complete start, stop, interruption, and resume path before changing shared audio code.

**Drawers and world interactions**
- Core and feature drawers share UI layers and mutual-exclusion rules; some interfaces are mounted on furniture.
- Feature code also extends world-interaction routing. Preserve open/close lifecycle, pointer-event rules, and routing when changing a feature.

## Main postMessage message names

| Direction | Messages |
|---|---|
| Music player → room | `musicReady`, `musicPlay`, `musicStop`, `musicPrevious`, `musicNext`, `musicToggle`, `musicLikeState`, `closeMusicPlayer` |
| Room → music player | `musicRoomState`, `musicRefreshLikes`, `musicOpenUploader` |
| Dress-up → room | `dressUpReady`, `dressUpApplyOutfit`, `closeDressUp` |
| Room → dress-up | `dressUpState` |
| UFO catcher → room | `ufoReady`, `prizeAlbumUpdated`, `closeUfo` |
| Room → UFO catcher | `roomPrizeAlbumSync`, `roomOpenScrapbook` |

This is a list of message discriminators, not payload definitions. When changing a message or payload, update and check both ends. The room remains authoritative for room-owned outfit and prize state.

## Browser storage

The room and apps store user data in browser `localStorage`, not in a cloud account. Keys currently include:

- `danjoshiRoom.v1` and related `danjoshiRoom.v1.*` feature keys — room and feature state.
- `danjoshiMusicLibraryV1` — music library/player state shared with the room.
- `danjoshiWrappedArtistImagesV1`, `danjoshiWrappedAlbumImagesV1` — cached artwork.
- `jpSongUnavailableNotesV1` — notes for unavailable Japanese-song entries.
- `danjoshiRoom.ufoPrizeAlbum.v1` — prize collection shared with the room.

Do not rename keys or change saved object shapes without a compatibility path. The wardrobe's applied outfit is saved by the room.

## Known caveats

- The Smule catalogue generator currently does not connect the tracked files in `assets/audio/smule/` to the local-audio fallback fields. Those files are not active fallback tracks.
- The livestream data contains a browser-visible YouTube Data API key. It cannot be secret in client-side code; restrict it to the intended referrers and API.
