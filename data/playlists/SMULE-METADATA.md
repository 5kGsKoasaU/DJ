# Smule catalog editing

The Smule archive is generated automatically from `smule.json`.

Do not edit `smule-catalog.json` directly; GitHub Actions regenerates it whenever the source playlist or metadata changes.

Edit `smule-metadata.json` to add your own details. Use each YouTube video ID as the key:

```json
{
  "videos": {
    "VIDEO_ID": {
      "uploaderName": "Your preferred uploader label",
      "hqImage": "https://example.com/high-resolution-thumbnail.jpg"
    }
  }
}
```

- `uploaderName` is optional. Leave it empty to hide the uploader label.
- `hqImage` is optional. When present, a magnifying-glass control appears over the normal thumbnail and opens this image in a new tab.
- The normal card thumbnail is generated from the playlist export. The HQ URL never replaces it.
- Keep the video ID exactly as it appears in `smule.json`.
- If a video disappears from the source playlist, its metadata stays in this file. If it is added back later, the manual details are reused.
