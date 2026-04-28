import re
from flask import Flask, jsonify, request
from ytmusicapi import YTMusic

app = Flask(__name__)


def extract_playlist_id(url: str) -> str:
    match = re.search(r"[?&]list=([a-zA-Z0-9_-]+)", url)
    if match:
        return match.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{10,}", url.strip()):
        return url.strip()
    raise ValueError(f"Could not extract playlist ID from: {url}")


def get_playlist_tracks(playlist_id: str) -> tuple[str, list[dict]]:
    yt = YTMusic()
    playlist = yt.get_playlist(playlist_id, limit=None)

    name = playlist.get("title", "Unknown Playlist")
    tracks = []

    for track in playlist.get("tracks", []):
        title = track.get("title", "Unknown Title")
        artists = track.get("artists") or []
        main_artist = artists[0].get("name", "Unknown Artist") if artists else "Unknown Artist"
        tracks.append({"name": title, "artist": main_artist})

    return name, tracks


@app.route("/playlist", methods=["GET"])
def playlist():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify({"error": "Missing 'url' query parameter"}), 400

    try:
        playlist_id = extract_playlist_id(url)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    try:
        playlist_name, tracks = get_playlist_tracks(playlist_id)
    except Exception as e:
        return jsonify({"error": f"Failed to fetch playlist: {str(e)}"}), 500

    if not tracks:
        return jsonify({"error": "No tracks found in this playlist"}), 404

    # Build the string: "song artist || song artist || ..."
    parts = [f"{t['name']} {t['artist']}" for t in tracks]
    track_string = " || ".join(parts) + " ||"

    return jsonify({
        "playlist_name": playlist_name,
        "string": track_string
    })


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "message": "YouTube Music Playlist API",
        "usage": "/playlist?url=<youtube_music_playlist_url>"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
