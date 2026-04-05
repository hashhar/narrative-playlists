import json
import os
import re
import time

import lyricsgenius
from spotipy import Spotify
from spotipy.oauth2 import SpotifyClientCredentials

SLEEP = 0.25  # seconds between Genius API calls

EXCLUDED_TERMS = [
    "(Remix)",
    "(Live)",
    # translations
    "(Türkçe Çeviri)",
    "(Traducción al Español)",
    "(Deutsche Übersetzung)",
]

_JUNK = r"remaster|remix|edit|live|acoustic|explicit|version|demo|reissue|deluxe|instrumental|karaoke|soundtrack|ost|feat\.?|featuring"


def clean_title(raw_title: str) -> str:
    title = raw_title
    # strip parenthesized/bracketed junk, e.g. "(Remastered 2009)", "[Live]"
    title = re.sub(rf"[\(\[\{{][^)\]\}}]*?({_JUNK})[^)\]\}}]*?[\)\]\}}]", "", title, flags=re.IGNORECASE)
    # strip dash-suffixed junk, e.g. "- Remastered" or "- Acoustic Version"
    title = re.sub(rf"\s*-\s*({_JUNK}).*$", "", title, flags=re.IGNORECASE)
    # collapse whitespace
    title = re.sub(r"\s{2,}", " ", title)
    # strip trailing whitespace/punctuation
    return title.strip(" -_").strip()


def primary_artist(artist_field: str) -> str:
    # two-pass split: first on , / & to isolate the lead name, then strip "feat."
    parts = re.split(r"\s*[,&]\s*", artist_field)
    first = re.split(r"\s+(feat\.?|featuring)\s+", parts[0], flags=re.IGNORECASE)[0]
    return first.strip()


def all_artists(artist_field: str) -> list[str]:
    # normalize "feat"/"featuring" to commas, then split on , / & for a flat list
    normalized = re.sub(r"\s+(feat\.?|featuring)\s+", ", ", artist_field, flags=re.IGNORECASE)
    artists = re.split(r"\s*[,&]\s*", normalized)
    return [a.strip() for a in artists if a.strip()]


def extract_track_id(url: str) -> str:
    url = url.strip()
    if url.startswith("spotify:track:"):
        return url.split(":")[-1]
    match = re.search(r"/track/([A-Za-z0-9]+)", url)
    if not match:
        raise ValueError(f"Cannot parse track id from {url}")
    return match.group(1)


def fetch_lyrics(genius, title, primary, full_artist_str):
    # Primary artist first, then remaining artists as fallback candidates
    candidates = [primary]
    for artist in all_artists(full_artist_str or primary):
        if artist != primary:
            candidates.append(artist)

    for artist in candidates:
        song = genius.search_song(title, artist)
        if song and song.lyrics:
            return song.lyrics.strip()
        time.sleep(SLEEP)  # rate-limit between attempts, not after a hit

    return ""


def load_cache(json_path: str) -> dict[str, dict]:
    if not os.path.exists(json_path):
        return {}
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            songs_list = json.load(f)
        cache = {}
        for song in songs_list:
            if not isinstance(song, dict) or "id" not in song:
                continue
            cache[song["id"]] = song
        return cache
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        print(f"Warning: Could not load {json_path}: {e}")
        return {}


def main():
    input_file = "tracks.txt"
    output_json = "songs.json"

    with open(input_file, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise RuntimeError("Set SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET env vars")
    spotify = Spotify(auth_manager=SpotifyClientCredentials(client_id=client_id, client_secret=client_secret))

    token = os.getenv("GENIUS_API_TOKEN")
    if not token:
        raise RuntimeError("Set GENIUS_API_TOKEN env var")
    genius = lyricsgenius.Genius(
        token,
        verbose=False,
        skip_non_songs=True,
        excluded_terms=EXCLUDED_TERMS,
    )

    cache = load_cache(output_json)
    print(f"Loaded {len(cache)} existing songs from {output_json}")

    songs = []
    for i, url in enumerate(urls, 1):
        track_id = None
        try:
            track_id = extract_track_id(url)

            if track_id in cache and cache[track_id].get("lyrics", "").strip():
                existing = cache[track_id]
                print(f"[{i}] {existing['title']} - {existing['artist']} [CACHED]")
                songs.append(existing)
                continue

            track = spotify.track(track_id)
            title = clean_title(track["name"])
            artist_str = ", ".join(a["name"] for a in track["artists"])
            artist = primary_artist(artist_str)
            print(f"[{i}] {title} - {artist} [FETCHING]")

            lyrics = fetch_lyrics(genius, title, artist, artist_str)
            time.sleep(SLEEP)

            songs.append({"id": track_id, "title": title, "artist": artist, "lyrics": lyrics})
        except Exception as e:
            print(f"  Error on {url}: {e}")
            if track_id is not None and track_id in cache:
                print(f"  Preserving existing data for {track_id}")
                songs.append(cache[track_id])
            else:
                # Placeholder keeps the output list aligned with input URL order
                songs.append({"id": url, "title": "", "artist": "", "lyrics": ""})

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(songs, f, ensure_ascii=False, indent=2)

    print(f"Wrote results to {output_json}")


if __name__ == "__main__":
    main()
