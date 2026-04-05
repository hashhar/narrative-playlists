# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
cp .env.template .env
# fill in .env with your credentials, then:
source .env
pip install -r requirements.txt
```

API credentials needed:
- `SPOTIPY_CLIENT_ID` / `SPOTIPY_CLIENT_SECRET` - from the Spotify Developer Dashboard
- `GENIUS_API_TOKEN` - from the Genius API client page

## Running the pipeline

```bash
# 1. Add Spotify track URLs to tracks.txt (one per line)

# 2. Fetch metadata + lyrics → songs.json
python script.py

# 3. Open a Claude web session and follow prompt_template.md
#    to curate the playlist into emotional stages

# 4. Export/save the resulting stage-ordered markdown from Claude
```

## Architecture

**`script.py`** - the lyrics pipeline. Reads `tracks.txt`, fetches track metadata from Spotify
and lyrics from Genius, writes `songs.json`. Idempotent: re-running skips any track already
in the cache with non-empty lyrics.

**`songs.json`** - the data file passed to Claude for curation. Schema:
```json
[
  {
    "id": "spotify_track_id",
    "title": "cleaned track title",
    "artist": "primary artist name",
    "lyrics": "full lyrics text"
  }
]
```
The list order matches `tracks.txt` line order. Position is meaningful - the 1-based line number
is used as the track's canonical index in Claude curation sessions.

**`prompt_template.md`** - the Claude web curation workflow. Read this before starting a session.

**`stages.md`** - the 8-stage emotional arc framework. Adapt stages for your theme.

## Key implementation details in script.py

- `clean_title()` strips remaster/remix/live/feat suffixes from Spotify track names before querying Genius - these suffixes cause Genius search to fail or return wrong results
- `fetch_lyrics()` tries the primary artist first, then falls back through all featured artists
- Failed tracks get placeholder entries `{id, title: "", artist: "", lyrics: ""}` to keep `songs.json` aligned with `tracks.txt` by position
