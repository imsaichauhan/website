#!/usr/bin/env python3
"""Fetch top 4 albums from Last.fm (last 30 days) and save data as JSON.

Expects environment variables:
  LASTFM_API_KEY
  LASTFM_USER
Reads from .lastfm.env if env vars are missing.
"""

import os
import sys
import json
import requests
import datetime
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COVERS_DIR = ROOT / "_assets" / "images" / "music-covers"
DATA_DIR = ROOT / "_data"
MUSIC_JSON = DATA_DIR / "music.json"

PLACEHOLDER_COLOUR = (127, 127, 127)   # matches #7f7f7f
PLACEHOLDER_SIZE = (300, 300)
MAX_ALBUMS = 4

def load_config():
    key = os.environ.get("LASTFM_API_KEY")
    user = os.environ.get("LASTFM_USER")
    if not key or not user:
        env_file = ROOT / ".lastfm.env"
        if env_file.exists():
            print(f"📄 Reading secrets from {env_file}")
            with open(env_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip()
                    if k == "LASTFM_API_KEY":
                        key = v
                    elif k == "LASTFM_USER":
                        user = v
    if not key or not user:
        print("❌ Missing LASTFM_API_KEY or LASTFM_USER env vars.")
        print("   Create a .lastfm.env file in the project root:")
        print("   LASTFM_API_KEY=your_key")
        print("   LASTFM_USER=your_username")
        sys.exit(1)
    return key, user

def fetch_albums(api_key, user):
    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        "method": "user.gettopalbums",
        "user": user,
        "period": "1month",
        "limit": MAX_ALBUMS,
        "api_key": api_key,
        "format": "json",
    }
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()
    if "topalbums" not in data or "album" not in data["topalbums"]:
        print("⚠️  No album data returned from Last.fm")
        return []
    return data["topalbums"]["album"]

def download_cover(url, path):
    try:
        r = requests.get(url, stream=True)
        r.raise_for_status()
        if "image" not in r.headers.get("content-type", ""):
            return False
        with open(path, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        return True
    except Exception:
        return False

def generate_placeholder(path):
    img = Image.new("RGB", PLACEHOLDER_SIZE, PLACEHOLDER_COLOUR)
    img.save(path, "JPEG", quality=85)

def process_album(album, index):
    title = album.get("name", "Unknown Album")
    artist = album.get("artist", {}).get("name", "Unknown Artist")
    images = album.get("image", [])
    large_url = ""
    if len(images) > 3 and images[3].get("#text"):
        large_url = images[3]["#text"]
    elif len(images) > 2 and images[2].get("#text"):
        large_url = images[2]["#text"]

    cover_path = COVERS_DIR / f"album{index+1}.jpg"

    # If cover already exists, preserve it (manual upload takes precedence)
    if not cover_path.exists():
        cover_ok = False
        if large_url:
            cover_ok = download_cover(large_url, cover_path)
        if not cover_ok:
            generate_placeholder(cover_path)

        try:
            with Image.open(cover_path) as im:
                im = im.convert("RGB")
                im = im.resize(PLACEHOLDER_SIZE, Image.LANCZOS)
                im.save(cover_path, "JPEG", quality=85)
        except Exception:
            generate_placeholder(cover_path)

    return {"title": title, "artist": artist, "file": f"album{index+1}.jpg"}

def main():
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    api_key, user = load_config()
    albums = fetch_albums(api_key, user)

    if not albums:
        print("⚠️  No albums found – generating placeholders")
        results = [{"title": "", "artist": "", "file": f"album{i+1}.jpg"} for i in range(MAX_ALBUMS)]
        for i in range(MAX_ALBUMS):
            generate_placeholder(COVERS_DIR / f"album{i+1}.jpg")
    else:
        results = []
        for i in range(MAX_ALBUMS):
            if i < len(albums):
                res = process_album(albums[i], i)
            else:
                placeholder_path = COVERS_DIR / f"album{i+1}.jpg"
                generate_placeholder(placeholder_path)
                res = {"title": "", "artist": "", "file": f"album{i+1}.jpg"}
            results.append(res)

    today = datetime.date.today()
    music_data = {
        "fetched_date": today.strftime("%-d %b %Y"),   # e.g. "29 Apr 2026"
        "fetched_iso": today.isoformat(),
        "albums": results,
    }

    with open(MUSIC_JSON, "w", encoding="utf-8") as f:
        json.dump(music_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Updated {MUSIC_JSON}")

if __name__ == "__main__":
    main()