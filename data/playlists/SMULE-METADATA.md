# Smule catalog editing

The Smule archive is generated automatically from `smule.json`.

Do not edit `smule-catalog.json` directly; GitHub Actions regenerates it whenever the source playlist or metadata changes.

## Recreating `smule.json`

The original playlist export was created manually with **yt-dlp** using its flat-playlist JSON output:

```bash
yt-dlp --flat-playlist -J "https://www.youtube.com/playlist?list=PLdff3md3f__U" > smule.json
```

What the command does:

- `yt-dlp` reads the YouTube playlist.
- `--flat-playlist` exports playlist-entry information without downloading each video's media or fully extracting every video page.
- `-J` outputs the playlist information as JSON.
- `> smule.json` saves that JSON output to a file named `smule.json` in the current working directory.

To recreate the file later, run the command from the repository root (or move the resulting file into `data/playlists/smule.json`). You need yt-dlp installed and available in your terminal. This command exports the playlist's current contents; it does not download the songs or create the manual Smule metadata.

After replacing `data/playlists/smule.json`, commit and push it. The GitHub Action will regenerate `smule-catalog.json`.

## Adding manual metadata

Edit `smule-metadata.json` to add your own details. Use each YouTube video ID as the key:

```json
{
  "videos": {
    "VIDEO_ID": {
      "singers": ["Uploader / first singer", "Additional singer"],
      "hqImage": "https://example.com/high-resolution-thumbnail.jpg",
      "smuleUrl": "https://www.smule.com/recording/...",
      "uploadDate": "2026-12-03"
    }
  }
}
```

- `singers` is an optional array of names. List the uploader first, followed by any other singers. The card displays the names in that order, and the first name is also used as the uploader label for playback.
- `hqImage` is optional. When present, a magnifying-glass control appears over the normal thumbnail and opens this image in a new tab.
- `smuleUrl` is optional. Paste the recording's full Smule URL here; the room's options button will show **OPEN IN SMULE** for that video and open this link. If it is blank, the external-link option is hidden for that Smule video.
- `uploadDate` is optional. Enter it as `YYYY-MM-DD`; it appears below the video title when provided.
- Numbered titles are automatically sorted by their leading number, highest to lowest. Unnumbered titles follow, keeping their source order.
- The normal card thumbnail is generated from the playlist export. The HQ URL never replaces it.
- Keep the video ID exactly as it appears in `smule.json`.
- If a video disappears from the source playlist, its metadata stays in this file. If it is added back later, the manual details are reused.
