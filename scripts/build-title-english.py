#!/usr/bin/env python3
"""Generate conservative Japanese-to-English video-title translations."""
from __future__ import annotations
import argparse, json, re, unicodedata
from pathlib import Path
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data/playlists/jp-song-catalog.json"
OUTPUT = ROOT / "data/playlists/title-english.json"
MODEL_NAME = "Helsinki-NLP/opus-mt-ja-en"
JAPANESE_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
LATIN_RE = re.compile(r"[A-Za-z]")

def contains_japanese(value: str) -> bool:
    return bool(JAPANESE_RE.search(unicodedata.normalize("NFKC", value)))

def load_existing() -> dict[str, str]:
    if not OUTPUT.is_file():
        return {}
    try:
        data = json.loads(OUTPUT.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    entries = data.get("titleEnglish", {}) if isinstance(data, dict) else {}
    if not isinstance(entries, dict):
        return {}
    return {str(k): str(v).strip() for k, v in entries.items()
            if str(k).strip() and str(v).strip()}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0,
                        help="Maximum missing titles to translate; 0 means all.")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be zero or a positive integer")
    if not CATALOGUE.is_file():
        raise SystemExit(f"Catalogue not found: {CATALOGUE}")

    data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    songs = data.get("songs") if isinstance(data, dict) else None
    if not isinstance(songs, list):
        raise SystemExit("The JP song catalogue has no valid songs array.")

    translations = load_existing()
    pending, seen = [], set()
    for song in songs:
        if not isinstance(song, dict):
            continue
        video_id = str(song.get("videoId") or song.get("id") or "").strip()
        title = str(song.get("title") or "").strip()
        if not video_id or not title or video_id in seen:
            continue
        seen.add(video_id)
        if video_id not in translations and contains_japanese(title):
            pending.append((video_id, title))
    if args.limit:
        pending = pending[:args.limit]
    if not pending:
        print("No untranslated Japanese titles found.")
        return

    print(f"Loading {MODEL_NAME} on CPU for {len(pending):,} titles...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    model.eval()
    model.to(torch.device("cpu"))

    added = skipped = 0
    batch_size = 8
    for start in range(0, len(pending), batch_size):
        batch = pending[start:start + batch_size]
        encoded = tokenizer([title for _, title in batch], return_tensors="pt",
                            padding=True, truncation=True, max_length=256)
        with torch.inference_mode():
            generated = model.generate(**encoded, num_beams=2, max_new_tokens=128)
        outputs = tokenizer.batch_decode(generated, skip_special_tokens=True)
        for (video_id, original), translated in zip(batch, outputs):
            translated = " ".join(translated.split()).strip(" \t\r\n-–—:;,.")
            if (not translated or translated.casefold() == original.casefold()
                    or contains_japanese(translated) or not LATIN_RE.search(translated)):
                skipped += 1
                continue
            translations[video_id] = translated
            added += 1
        completed = min(start + len(batch), len(pending))
        if completed % 80 == 0 or completed == len(pending):
            print(f"Processed {completed:,}/{len(pending):,}; added {added:,}; skipped {skipped:,}")

    result = {"version": 1, "titleEnglish": translations}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(OUTPUT.suffix + ".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
                         encoding="utf-8")
    temporary.replace(OUTPUT)
    print(f"Saved {len(translations):,} translations; new: {added:,}; skipped: {skipped:,}")

if __name__ == "__main__":
    main()
