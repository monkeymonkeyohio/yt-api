from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ytmusicapi import YTMusic

app = FastAPI(title="AURA YouTube Music API")

# Allow requests from any frontend or Cloudflare Worker
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

ytmusic = YTMusic()


def format_track(item: dict) -> dict:
    # Grab the highest-resolution thumbnail available
    thumbnails = item.get("thumbnails", [])
    thumb_url = thumbnails[-1]["url"] if thumbnails else ""

    # Join multiple artists into a single string
    artists = item.get("artists", [])
    artist_name = (
        ", ".join(a["name"] for a in artists if a.get("name"))
        if artists
        else "Unknown Artist"
    )

    # Extract album name if present
    album = item.get("album")
    album_name = album.get("name", "") if isinstance(album, dict) else ""

    return {
        "videoId": item.get("videoId"),
        "title": item.get("title", "Unknown Title"),
        "artist": artist_name,
        "album": album_name,
        "thumbnail": thumb_url,
        "duration": item.get("duration", "0:00"),
        "duration_seconds": item.get("duration_seconds", 0),
    }


@app.get("/")
def health_check():
    return {"status": "AURA YouTube Music API is running"}


@app.get("/trending")
def get_trending(genre: str = ""):
    try:
        clean_genre = genre.strip()
        if clean_genre and clean_genre.lower() not in ["all", "trending"]:
            query = f"{clean_genre} top hits"
        else:
            query = "top hits 2026"

        results = ytmusic.search(query, filter="songs", limit=25)
        tracks = [format_track(t) for t in results if t.get("videoId")]
        return {"tracks": tracks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/search")
def search_tracks(q: str = "", limit: int = 25):
    if not q.strip():
        return {"tracks": []}
    try:
        safe_limit = max(1, min(limit, 50))
        results = ytmusic.search(q.strip(), filter="songs", limit=safe_limit)
        tracks = [format_track(t) for t in results if t.get("videoId")]
        return {"tracks": tracks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
