from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ytmusicapi import YTMusic

app = FastAPI()

# Allow requests from your frontend (and later your Cloudflare Worker)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

ytmusic = YTMusic()

def format_track(item):
    # Extract the highest resolution thumbnail available
    thumbnails = item.get("thumbnails", [])
    thumb_url = thumbnails[-1]["url"] if thumbnails else ""
    
    # Extract artist names
    artists = item.get("artists", [])
    artist_name = ", ".join(a["name"] for a in artists) if artists else "Unknown Artist"

    return {
        "videoId": item.get("videoId"),
        "title": item.get("title", "Unknown Title"),
        "artist": artist_name,
        "thumbnail": thumb_url,
        "duration": item.get("duration", "0:00"),
    }

@app.get("/")
def health_check():
    return {"status": "AURA YouTube Music API is running"}

@app.get("/trending")
def get_trending():
    try:
        charts = ytmusic.get_charts(country="US")
        # Grab top songs or trending videos from the chart response
        raw_tracks = charts.get("songs", {}).get("items", []) or charts.get("trending", {}).get("items", [])
        tracks = [format_track(t) for t in raw_tracks if t.get("videoId")]
        return {"tracks": tracks[:20]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
def search_tracks(q: str):
    if not q.strip():
        return {"tracks": []}
    try:
        results = ytmusic.search(q, filter="songs", limit=20)
        tracks = [format_track(t) for t in results if t.get("videoId")]
        return {"tracks": tracks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
