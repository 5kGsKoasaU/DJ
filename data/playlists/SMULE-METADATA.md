# Smule catalogue editing

The Smule catalogue is generated from `smule.json` and `smule-metadata.json`. Do not edit `smule-catalog.json` directly; the generator rebuilds it.

## Refresh the playlist export

From the repository root, run:

```bash
yt-dlp --flat-playlist -J "https://www.youtube.com/playlist?list=PLdff3md3f__U" > data/playlists/smule.json
```

This exports the playlist's current entries as JSON. It does not download audio or create the manual metadata. Commit the updated source file; the Smule catalogue workflow regenerates `smule-catalog.json`.

## Add or edit manual metadata

Edit `smule-metadata.json`. Use the YouTube video ID as the key under `videos`:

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

All fields are optional:

- `singers` — names in display order; the first is used as the uploader label.
- `hqImage` — optional high-resolution image opened by the card's image control.
- `smuleUrl` — optional link to the Smule recording.
- `uploadDate` — optional date in `YYYY-MM-DD` format.

Keep video IDs exactly as they appear in `smule.json`. Numbered titles are sorted by their leading number, highest first; unnumbered titles retain their source order. Metadata is retained even if an entry temporarily disappears from the playlist.
