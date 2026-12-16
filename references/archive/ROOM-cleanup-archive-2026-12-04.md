# Historical room cleanup archive — 2026-12-04

> Historical record only. These notes describe changes and experiments made against older room-source snapshots. They are not a current implementation guide. The active standalone room is `pages/room.html`; inspect that file and current Git history before applying or reverting anything below.

This file preserves code removed from `references/ROOM.html` during the structural cleanup. The archived snippets are intentionally not loaded by the room.

## 1. Unused temporary record-player artwork

**Original location:** `references/ROOM.html`, around lines 1711–1775  
**Reason for removal:** The `RECORD_PLAYER_TEST_PARTS` constant had no references anywhere else in the file. The temporary test props had already been removed; this was leftover SVG artwork that no longer participated in rendering.

```js
const RECORD_PLAYER_TEST_PARTS = {
      turntable: `<g class="room-turntable room-turntable-back" data-part="turntable">
            <path fill="#875426" d="M376,128c13.6,0,24,11.2,24,24c0,9.6-5.6,18.4-14.4,21.6c0.8-0.8,1.6-0.8,2.4-1.6c2.4-3.2,4-8,4-12c0-12.8-10.4-24-24-24c-4.8,0-8.8,1.6-12,4c-0.8,0.8-0.8,1.6-1.6,2.4C357.6,133.6,366.4,128,376,128z"/>
            <polygon fill="#42210B" points="424,240 424,224 440,224 440,240 448,240 448,256 440,256 440,272 448,272 448,288 440,288 440,304 448,304 448,320 440,320 440,336 424,336 424,320 416,320 416,304 424,304 424,288 416,288 416,272 424,272 424,256 416,256 416,240"/>
            <circle fill="#EE5656" cx="432" cy="416" r="8"/>
            <path fill="#42210B" d="M432,408c-4,0-8,4-8,8s4,8,8,8s8-4,8-8S436,408,432,408z M408,416c0-13.6,10.4-24,24-24s24,10.4,24,24s-10.4,24-24,24S408,429.6,408,416z"/>
            <path fill="#996632" d="M392,160c0,4.8-1.6,8.8-4,12c-0.8,0.8-1.6,0.8-2.4,1.6s-2.4,0.8-3.2,0.8c-0.8,0-1.6,0.8-2.4,0.8s-0.8,0-1.6,0c-0.8,0-1.6,0-2.4,0c-13.6,0-24-11.2-24-24c0-0.8,0-1.6,0-2.4c0-0.8,0-0.8,0-1.6s0-1.6,0.8-2.4c0-0.8,0.8-2.4,0.8-3.2c0.8-0.8,0.8-1.6,1.6-2.4c4-2.4,8-4,12-4C381.6,136,392,147.2,392,160z"/>
            <path fill="#42210B" d="M378.4,176c0.8,0,0.8,0,1.6,0C379.2,176,379.2,176,378.4,176z"/>
            <circle fill="#EE5656" cx="368" cy="416" r="8"/>
            <g fill="#42210B">
              <path d="M368,392c13.6,0,24,10.4,24,24s-10.4,24-24,24s-24-10.4-24-24S354.4,392,368,392z M368,424c4,0,8-4,8-8s-4-8-8-8s-8,4-8,8S364,424,368,424z"/>
              <path d="M352,149.6c0-0.8,0-0.8,0-1.6C352,148.8,352,148.8,352,149.6z"/>
            </g>
            <circle fill="#B37D4D" cx="332" cy="316" r="12"/>
            
            </g>

<g class="room-turntable room-turntable-front" data-part="turntable">
            <rect x="48" y="408" width="96" height="16" fill="#FFF8EF"/>
            <path fill="#FFF8EF" d="M376,96H184H48v136v136h136h280V96H376z M184,360c-70.4,0-128-57.6-128-128s57.6-128,128-128s128,57.6,128,128c0,24-6.4,47.2-18.4,66.4C271.2,335.2,230.4,360,184,360z M384,191.2v84l-27.2,27.2c2.4,4,3.2,8,3.2,13.6c0,15.2-12.8,28-28,28s-28-12.8-28-28c0-4.8,1.6-9.6,3.2-13.6c4.8-8.8,14.4-14.4,24.8-14.4c4.8,0,9.6,1.6,13.6,3.2l22.4-22.4v-77.6c-18.4-4-32-20-32-39.2c0-22.4,17.6-40,40-40s40,17.6,40,40C416,171.2,402.4,187.2,384,191.2z M448,256h-8v16h8v16h-8v16h8v16h-8v16h-16v-16h-8v-16h8v-16h-8v-16h8v-16h-8v-16h8v-16h16v16h8V256z"/>
            <g fill="#42210B">
              <path d="M376,96H184H48v136v136h136h280V96H376z M432,384H152H40c-4.8,0-8-4-8-8V88c0-4.8,3.2-8,8-8h432c4,0,8,3.2,8,8v288c0,4-4,8-8,8H432z"/>
              <path d="M144,424v-16H48v16H144z M40,392h112c4,0,8,4,8,8v32c0,4-4,8-8,8H40c-4.8,0-8-4-8-8v-32C32,396,35.2,392,40,392z"/>
            </g>
            <path fill="#996632" d="M16,64v384h136h280h64V64H16z M160,432c0,4-4,8-8,8H40c-4,0-8-4-8-8v-32c0-4,4-8,8-8h112c4,0,8,4,8,8V432z M368,440c-13.6,0-24-11.2-24-24c0-13.6,10.4-24,24-24s24,10.4,24,24C392,428.8,381.6,440,368,440z M432,440c-13.6,0-24-11.2-24-24s10.4-24,24-24s24,10.4,24,24C456,428.8,445.6,440,432,440z M480,376c0,4-4,8-8,8h-40H152H40c-4,0-8-4-8-8V88c0-4.8,3.2-8,8-8h432c4,0,8,3.2,8,8V376z"/>
            <path fill="#42210B" d="M496,448V64H16v384h136h280H496z M512,56v400c0,4-4,8-8,8H8c-4.8,0-8-4-8-8V56c0-4.8,3.2-8,8-8h496C508,48,512,51.2,512,56z"/>
            <path fill="#E0CBB5" d="M376,96l28.8,7.2c20.8,4.8,35.2,24,35.2,44.8v76v16h8v16h-8v16h8v16h-8v16h8v16h-8v16l0,0c0,9.6-6.4,16.8-16,18.4L344,368h120V96H376z"/>
            </g>
`,
      platter: `<g class="room-platter room-vinyl-disc" data-part="platter">
            <circle cx="184" cy="232" r="112" fill="#B37D4D"/>
            <circle cx="184" cy="232" r="108" fill="#42210B"/>
            <g class="room-vinyl-surface">
              <circle cx="184" cy="232" r="104" fill="#140b11"/>
              <g fill="none" stroke="#080407">
                <circle cx="184" cy="232" r="100" stroke-width="3"/>
                <circle cx="184" cy="232" r="94" stroke-width="2"/>
                <circle cx="184" cy="232" r="88" stroke-width="3"/>
                <circle cx="184" cy="232" r="82" stroke-width="2"/>
                <circle cx="184" cy="232" r="76" stroke-width="3"/>
                <circle cx="184" cy="232" r="70" stroke-width="2"/>
                <circle cx="184" cy="232" r="64" stroke-width="3"/>
                <circle cx="184" cy="232" r="58" stroke-width="2"/>
                <circle cx="184" cy="232" r="52" stroke-width="3"/>
              </g>
              <g fill="none" stroke="#3b2730" opacity=".55">
                <circle cx="184" cy="232" r="97" stroke-width="1"/>
                <circle cx="184" cy="232" r="91" stroke-width="1"/>
                <circle cx="184" cy="232" r="85" stroke-width="1"/>
                <circle cx="184" cy="232" r="79" stroke-width="1"/>
                <circle cx="184" cy="232" r="73" stroke-width="1"/>
                <circle cx="184" cy="232" r="67" stroke-width="1"/>
                <circle cx="184" cy="232" r="61" stroke-width="1"/>
                <circle cx="184" cy="232" r="55" stroke-width="1"/>
              </g>
            </g>
            <g class="room-vinyl-label" data-artwork-slot="center-label"></g>
            <circle cx="184" cy="232" r="8" fill="#FFF8EF" stroke="#42210B" stroke-width="3"/>
            <circle cx="184" cy="232" r="2.5" fill="#42210B"/>
          </g>`,
      tonearm: `<g class="room-tonearm" data-part="tonearm">
            <path fill="#42210B" d="M344,316c0-6.4-5.6-12-12-12s-12,5.6-12,12s5.6,12,12,12S344,322.4,344,316z M400,152c0-12.8-10.4-24-24-24c-9.6,0-18.4,5.6-21.6,14.4c-0.8,0.8-0.8,2.4-0.8,3.2s-0.8,1.6-0.8,2.4c0,0.8,0,0.8,0,1.6s0,1.6,0,2.4c0,12.8,10.4,24,24,24c0.8,0,1.6,0,2.4,0s0.8,0,1.6,0c0.8,0,1.6,0,2.4-0.8c0.8,0,2.4-0.8,3.2-0.8C394.4,170.4,400,161.6,400,152z M376,112c22.4,0,40,17.6,40,40c0,19.2-13.6,35.2-32,39.2v84l-27.2,27.2c2.4,4,3.2,8.8,3.2,13.6c0,15.2-12.8,28-28,28s-28-12.8-28-28c0-4.8,1.6-9.6,3.2-13.6c4.8-8.8,14.4-14.4,24.8-14.4c4.8,0,9.6,1.6,13.6,3.2l22.4-22.4v-77.6c-18.4-4-32-20-32-39.2C336,129.6,353.6,112,376,112z"/>
            </g>
`
    };
```

The real record player remains implemented through the production `RECORD_PLAYER_PARTS` definition and its existing prop renderer.

## 2. Superseded drawer-input font-size rule

**Original location:** `room-balanced-fonts-and-live-art-editing` style block  
**Reason for removal:** This set the same drawer input selectors to `font-size: 9px !important`, but a later `room-requested-fixes-v2` rule sets those exact selectors to `19.5px !important`. The earlier declaration could never win in the cascade and was dead CSS.

```css
.side-drawer input, .side-drawer select, .side-drawer textarea,
  .feature-drawer input, .feature-drawer select, .feature-drawer textarea,
  #buildDrawer input, #buildDrawer select, #buildDrawer textarea {
    font-size: 9px !important;
  }
```

## Preserved intentionally

- The production record-player SVG parts and the seven-section vinyl mapping.
- The existing script section order, including deferred registration of extension props after the base state loader. That ordering is dependency-sensitive.
- Responsive and feature-specific CSS overrides whose later declarations intentionally supersede earlier defaults.


## 3. Redundant or invalid CSS fragments

The following fragments were removed after checking their earlier declarations and confirming that the later copies did not change the cascade outcome. The empty selector was invalid CSS and had no effect.

```css
 { display:flex;gap:6px; }
#buildDrawer .build-catalog-art { cursor:grab; }
#buildDragGhost { padding:0!important;border:0!important;background:transparent!important;box-shadow:none!important;overflow:visible;display:none; }
#buildDrawer .build-head-actions { display:flex; flex-wrap:wrap !important; justify-content:flex-end; }
#buildDrawer .build-tabs { display:flex; flex-wrap:wrap !important; overflow:visible !important; }
#dialogue .dbox, #dialogue .dlayer { overflow:visible !important; }
#buildDrawer.side-drawer, #buildDrawer.side-drawer.open { left:8px !important; right:8px !important; width:calc(100vw - 16px) !important; max-width:none !important; }
```

The following declarations were also removed from the late override block because the same values already applied earlier and were not superseded in between:

```css
#buildDrawer .build-head-actions { display:flex; }
#buildDrawer .build-tabs { display:flex; }
#dialogue .dbox, #dialogue .dlayer { overflow:visible !important; }
#buildDrawer.side-drawer, #buildDrawer.side-drawer.open { max-width:none !important; }
#buildDragGhost { display:none; }
```


## 4. Retired room BGM alternative

The room's BGM is fixed to Gymnopédie. The old Nocturne entry was unreachable because `setTrack()` always resets `audioPrefs.track` to `0`; Nocturne is managed by the separate UFO catcher. The alternate-source error handler only referenced the retired Nocturne entry and could never provide a fallback for the active Gymnopédie track.

```js
{
      label: 'Nocturne Op. 9 No. 2 (Chopin) - arr. 8-BIT CLASSICS',
      url: 'https://raw.githubusercontent.com/5kGsKoasaU/DJ/refs/heads/main/assets/audio/bgm/nocturneop9no2chopin8bitclassics%20.m4a',
      alt: 'https://github.com/5kGsKoasaU/DJ/raw/refs/heads/main/assets/audio/bgm/nocturneop9no2chopin8bitclassics%20.m4a'
    }
let triedAlt = false;

bgm.addEventListener('error', () => {
  const t = TRACKS[audioPrefs.track];
  if (t.alt && !triedAlt) {
    triedAlt = true;
    bgm.src = t.alt;
    if (audioWanted && !audioPrefs.muted && !ufoOpen && !roomAudioBlocked && !backgroundMediaSlots.size) bgm.play().catch(() => { });
  }
});
```

Existing saved `track: 1` values remain safe: `loadSave()` clamps the stored index to the current `TRACKS.length - 1`, and `setTrack()` explicitly selects index `0`.

## 5. Removed obsolete media-prompt parameters

The old prompt-related parameters were never read by `requestBackgroundMedia()`. The television and radio callers only forwarded those unused values, so the signatures and call arguments have been simplified without changing the immediate-stop media arbitration behavior.

```js
function requestBackgroundMedia(key, label, skipPrompt = false)
async function openTelevision(instanceId = null, skipMediaPrompt = false)
function startRadioStream(propEl, skipMediaPrompt = false)
```


## 6. Lamp toggle redraw regression

**Original location:** `references/ROOM.html`, world-target handler for `id === 'lamp'`.

The old handler called `renderAllPropInstances()` whenever the lamp was switched. That function redraws every duplicated prop. The record-player instance renderer preserves its live music UI by temporarily removing and reattaching its DOM nodes; doing that to the active player can disrupt its embedded YouTube iframe.

The lamp's on/off appearance is controlled entirely by the `lamp-unlit` CSS class, so a full prop redraw is unnecessary. The corrected handler updates that class on every lamp element and updates the glow without touching other props.

```js
      if (id === 'lamp') {
        state.lampLit = !state.lampLit;
        renderProp(PROP_BY_ID.lamp); renderAllPropInstances(); placeGlows(); save();
        retroSfx.play('switch'); say(state.lampLit ? 'A warm little glow fills the room.' : 'The lamp clicks off.', 2100); return;
      }
```
## 7. Build-history redraw and stale drawer selector

### Avoid rebuilding unchanged record players during build-history restores

**Original location:** `references/ROOM.html`, `applyBuildSnapshot()`, `renderAllProps()`, and `renderAllPropInstances()`.

The previous snapshot restore path called `renderAllProps()` and then immediately called `renderAllPropInstances()` and `placeClaw()` again. However, `renderAllProps()` already performs both operations. The extra calls redrew every duplicated prop a second time.

More importantly, both full-render functions rebuilt record-player markup even when the snapshot changed an unrelated item. The renderer temporarily detaches and reattaches the live music interface; doing this to an embedded YouTube iframe can interrupt playback.

The restore path now:
- skips the base record player when its saved state is unchanged;
- skips duplicated record players whose state is unchanged and whose existing DOM element is still mounted;
- still redraws changed record players and all other props normally;
- updates the vinyl presentation and floating video window after the restore;
- relies on `renderAllProps()` for the instance render and claw placement instead of repeating those operations.

The redundant calls removed from the old one-line implementation were:

```js
renderAllProps();
renderAllPropInstances();
placeClaw();
```

The replacement uses optional skip sets in the render helpers, so changed record-player state is still applied when required.

### Remove the stale Build drawer selector

The late shared drawer typography selector still listed `#deskDrawer`, but no element or runtime-created drawer with that ID exists in `ROOM.html`. The selector was removed; the other listed drawer selectors remain unchanged.

```css
#bookDrawer, #sleepDrawer, #deskDrawer, #timerDrawer,
```

becomes:

```css
#bookDrawer, #sleepDrawer, #timerDrawer,
```

**Audit note:** The event-listener pass found the radio audio listeners are registered once at feature initialization, not each time the radio is started. Persistent room-level handlers and listeners attached to short-lived DOM nodes have different lifetimes; no broad listener-removal sweep was made because that would risk breaking the room's long-lived interactions.
## 8. Remove idle coffee-arrival polling

**Original location:** `references/ROOM.html`, the coffee-machine feature in section 10.11.

The original implementation started a permanent 160 ms interval during room initialization. Most of the time it only checked `coffeePending` and immediately returned, so the room kept waking up a timer even when nobody had requested coffee.

The permanent polling block was removed:

```js
setInterval(() => {
  if (!coffeePending || Math.abs(npc.x - npc.tx) > 5 || Math.abs(npc.y - npc.ty) > 5) return;
  // Start the coffee-drinking sequence...
}, 160);
```

It is now an on-demand timeout chain: `makeCoffee()` schedules the first arrival check, and `finishCoffeeArrival()` schedules another check only while the NPC is still walking. Once the NPC arrives—or if the pending request has already ended—the chain stops. The brewing animation, dialogue, sound, and 5.2-second drinking sequence are unchanged.

## 9. Release the TV audio slot when no player starts

**Original location:** `references/ROOM.html`, `renderTvStream()` and `renderTvEmptyState()`.

The TV reserves the shared audio slot before it loads its livestream catalogue. That prevents another media feature from starting during the loading window. Two terminal failure paths did not release that reservation:

- a configured YouTube entry could not produce a valid embed URL;
- the Untalkative Bunny fallback playlist failed to load after no livestreams were available.

In either case, the TV displayed an unavailable/error state but still occupied the shared media slot. This could leave room BGM paused even though the TV had no player running.

Both failure branches now clear `tvMediaClaimed` and call `releaseBackgroundMedia('television')`. The slot is claimed again normally if the user selects another stream or retries playback.

No functional code was removed in this fix; the archive records the missing cleanup paths and the correction.

## 10. Prevent a pending record-player load from starting over another media source

**Original location:** `references/ROOM.html`, the record-player media hooks and `startRoomMusicPlayback()`.

The room reserved the record-player media slot before awaiting the YouTube IFrame API. If radio or TV was started during that loading window, the media controller correctly stopped and discarded the record-player slot—but the asynchronous startup had no check to prevent its later-created YouTube player from autoplaying anyway. That could make the record player start over the newly selected media source.

The startup path now:
- creates the YouTube player with autoplay disabled;
- tracks whether the player has reached `onReady`;
- loads the selected video only when the record-player slot is still active;
- cues the video without playing when another source has taken the slot;
- guards the PLAYING state event so a late callback cannot mark an unclaimed record player as active;
- preserves temporary-interruption intent while the player is still initializing, allowing the resume hook or the later `onReady` callback to restart it safely.

The previous autoplay setting was:

```js
playerVars:{ autoplay:1, controls:0, fs:0, disablekb:1, modestbranding:1, rel:0, playsinline:1, enablejsapi:1, origin:location.origin },
```

It is now `autoplay:0`; the room explicitly starts playback after confirming that the record player still owns the shared media slot.

This is a targeted lifecycle guard rather than a general rewrite of the media controller.

## 11. Attach Focus Mode to the desk and chair

**Original location:** `references/ROOM.html`, Focus Mode world-click routing and final `activateWorldTarget()` wrapper.

Focus Mode previously depended on the small HUD button. The desk-and-chair prop itself had no action, even though the Focus Mode robot was already positioned beside the desk.

The desk-and-chair prop now toggles Focus Mode directly:
- clicking it in normal room mode turns Focus Mode on;
- clicking it again while Focus Mode is active turns Focus Mode off;
- while Focus Mode is active, all other world interactions remain blocked except the desk/chair toggle and the personal notebook;
- the notebook continues to open the notes/task-list station.

The existing HUD button remains as an alternate toggle. This change adds the natural in-room interaction without removing the existing control or changing Focus Mode's audio, robot-care, lamp, or pet behaviour.

## 12. Route desk clicks directly to Focus Mode

**Original location:** `references/ROOM.html`, the overlap-aware world click handler.

The first desk interaction change relied entirely on `getWorldCandidates()` and transformed world-coordinate hit testing. That path was not reliably activating the desk control in the live room, even though the desk's DOM element was receiving pointer input.

The click handler now checks whether the actual event target is inside `.prop[data-id="desk"]` and routes that click directly to the existing desk action. This avoids a second coordinate calculation for this one dedicated control. The normal world-candidate and overlap chooser logic remains unchanged for all other props. No existing functional code was removed.


## 13. Route desk clicks through the global capture handler

**Original location:** `references/ROOM.html`, the global document-level click sound handler and the world-level click router.

The previous direct-desk check was placed on the `#world` click handler. Although the generic click sound was heard, that sound is emitted by a separate document-level capture listener; it did not prove that the world handler was receiving and processing the desk click. The desk action is now handled in that same document-level capture listener, before the event can be intercepted by the room's world routing. The redundant desk special-case was removed from the world handler.

Focus Mode also explicitly restores pointer events to the desk while it disables the other props. This keeps the desk available as the exit control after Focus Mode has been activated.

No existing feature behavior was intentionally removed. The ordinary world hit-testing and overlap chooser remain responsible for every other prop.


## 14. Roll back the document-capture desk click experiment

The document-level capture-handler experiment in section 13 was reverted after it caused regressions in other room apps (UFO catcher, dress-up, and music). The desk-specific routing has been returned to the world click handler, and the document-level click listener is back to its original sound-only responsibility. The desk pointer-event exception added for this experiment was also removed. Section 13 is retained as a record of the attempted approach, not as current implementation guidance.


## 15. Restore the desk as the Focus Mode exit control

**Original location:** `references/ROOM.html`, Focus Mode CSS in the runtime feature stylesheet.

The previous rollback removed the desk's pointer-event exception along with the document-capture experiment. That left a mismatch: the world click handler still had a direct `.prop[data-id="desk"]` route and the Focus Mode action wrapper still allowed the desk, but CSS made every prop—including the desk—ignore pointer input. As a result, Focus Mode could be entered but not exited by clicking the desk. Since Focus Mode intentionally disables other room props, this also made the UFO catcher, closet/dress-up, and record-player/music controls appear unavailable until Focus Mode was exited.

The correction restores pointer events only to the desk and notebook while Focus Mode is active. The existing world-level desk click route remains in place; the document-level click listener remains sound-only. All other props, the NPC, claw, pets, and pet cleanup remain non-interactive during Focus Mode as intended. Exiting through the desk restores normal room interactions, including UFO catcher, dress-up, and music.

No interaction handlers were moved or removed.

## 16. Make the desk Focus Mode trigger independent of the prop dispatcher

**Original location:** `references/ROOM.html`, the world-level click handler for `.prop[data-id="desk"]`.

The desk's dedicated click route previously passed its action through the general `activateWorldTarget()` dispatcher. That dispatcher is extended by multiple feature bundles, while Focus Mode itself is owned by the room extension bundle. This added an unnecessary dependency to the one control that must always remain available to enter and exit Focus Mode.

The desk click now calls `setFocusMode(!focusModeActive)` directly, after starting audio and before playing its switch sound. It no longer depends on the prop dispatcher or its wrapper order. The regular dispatcher remains unchanged for all other props, and the existing Focus Mode restrictions on the other apps remain intentional while the mode is active.

No app launch handlers or global capture listeners were changed. The robot's existing animation loop and creation logic were also left intact; this change isolates the desk trigger first so its activation can be verified without introducing another app-startup regression.


## 17. Remove orphaned Focus Mode HUD-button references

**Original location:** `references/ROOM.html`, the Focus Mode extension and its late feature stylesheet.

The room HUD contains only the Build Mode and Options buttons; the old `#focusModeBtn` element had already been removed. The Focus Mode feature still queried that missing element, conditionally updated its active state, attempted to attach a click listener, and retained CSS rules for its appearance and size. Those references were inert because the query returned `null`, but they left the feature coupled to a control that no longer exists.

Removed the unused button lookup, button-state updates, click-listener registration, and button-only CSS. The `setFocusMode()` function remains in place and is still called by the desk's dedicated world-click route. The desk trigger, Focus Mode state transitions, robot behavior, and intentional Build/Options disabling while Focus Mode is active were not changed.


## 18. Commit Focus Mode state before cleanup

**Original location:** `references/ROOM.html`, `setFocusMode(true)`.

The activation path previously set `roomAudioBlocked = true` and then ran UFO, media, drawer, dialogue, lamp, and BGM cleanup before setting `focusModeActive`, applying the Focus Mode CSS state, creating the care robot, and displaying the activation dialogue. A synchronous failure in any intermediate cleanup step could therefore leave room audio blocked while the actual mode and all visible feedback remained inactive.

The activation sequence now commits `focusModeActive`, the root/world state markers, the robot's initial position, and the activation dialogue immediately after blocking audio. The remaining cleanup runs afterward inside a guarded block. If a cleanup operation fails, the error is logged but the mode remains visibly and functionally active rather than silently stopping halfway through.

No click handlers, prop dispatchers, app launch handlers, robot task logic, or Focus Mode exit behavior were changed.


## 19. Keep the lamp independent and preserve desk tools during Focus Mode

**Original location:** `references/ROOM.html`, `setFocusMode()`, the final prop-action wrapper, and Focus Mode pointer-event rules.

Three Focus Mode interaction issues were corrected:

- Focus Mode no longer changes `state.lampLit`, redraws the lamp, or saves a lamp-state change. The lamp's saved on/off state is now changed only by clicking the lamp itself (apart from loading its saved state).
- The alarm-clock prop is now an allowed Focus Mode interaction, so its existing Pomodoro drawer and controls remain usable while Focus Mode is active.
- The notebook remains an allowed Focus Mode interaction, with pointer events explicitly enabled alongside the desk and alarm clock. Its existing notes and task-list actions remain unchanged.

The previous Focus Mode cleanup line that switched the lamp off was removed:

```js
if (state.lampLit) { state.lampLit = false; renderProp(PROP_BY_ID.lamp); placeGlows(); save(); }
```

The Focus Mode interaction allowlist now includes `desk`, `notebook`, and `alarmClock`. No Pomodoro timer logic, notebook data, or lamp click behavior was rewritten.


## 20. Rebuild the Pomodoro menu panel before opening it

**Original location:** `references/ROOM.html`, `buildPomodoroPropDrawer()`.

The Pomodoro drawer replaces its contents with `innerHTML` each time it opens or refreshes. Standard room menus place their content inside a `.room-menu-panel`, maintained by a MutationObserver. Because that observer runs asynchronously, the first open could expose the rebuilt drawer before its panel structure had been restored.

Added a synchronous `ensureRoomMenuPanel(timerDrawer)` call immediately after rebuilding the Pomodoro contents and before opening/styling the drawer. This keeps the shared overlay structure in place at the moment the clock is clicked. The Pomodoro controls and timer behavior are unchanged.


## 21. Route Pomodoro clock clicks through the Focus Mode capture handler

**Original location:** `references/ROOM.html`, the scene-level capture-phase click handler around the Focus Mode interaction gate.

The previous Pomodoro fix allowed `alarmClock` through the later `activateWorldTarget()` wrapper and enabled its pointer events, but the earlier scene capture handler still searched only for `desk` and `notebook` while Focus Mode was active. It intercepted the click and returned before the clock's normal action could run.

Added `alarmClock` to that earlier capture handler's Focus Mode allowlist. Clock clicks can now reach the existing `openPomodoroProp()` route. No timer logic or drawer implementation was changed in this pass.
