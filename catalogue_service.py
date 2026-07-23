"""
Catalogue Service for Shamzam
-------------------------------
This service manages the music tracks catalogue.
It implements endpoints to add, list, and delete tracks.
"""

from flask import Flask, request, jsonify
from repository import TrackRepository # Repository handles SQLite database operations
import base64

app = Flask(__name__)

# Create a repository instance 
repo = TrackRepository()

@app.route('/tracks', methods=['POST'])
def add_track():
    """
    Endpoint to add a new track to the catalogue (S1).
    Expects:
      - form field 'title'
      - form field 'artist'
      - optional file upload in field 'file' (audio file)
    Returns:
      - 201 Created with JSON: { "message": "Track added", "track_id": <id> }
      - 400 Bad Request if missing required data or file issues
      - 500 Internal Server Error on DB error
    """
    # Retrieve form data
    title = request.form.get('title')
    artist = request.form.get('artist')

    if not title or not artist:
        return jsonify({'error': "Missing 'title' or 'artist'"}), 400

    # Check if an audio file is provided in the 'file' field and encode as base64
    audio_base64 = None
    if 'file' in request.files:
        audio_file = request.files['file']
        if audio_file.filename != "":
            audio_bytes = audio_file.read()
            audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
        else:
            return jsonify({'error': "No selected file"}), 400

    try:
        track_id = repo.insert({
            "title": title,
            "artist": artist,
            "audio_base64": audio_base64
        })
    except Exception as e:
        return jsonify({'error': f'Database error: {e}'}), 500

    return jsonify({'message': 'Track added', 'track_id': track_id}), 201

@app.route('/tracks', methods=['GET'])
def list_tracks():
    """
    Endpoint to list all tracks in the catalogue (S3).
    Returns:
      - 200 OK with a JSON array of track objects if tracks exist.
      - 200 OK with a message if the catalogue is empty.
      - 500 Internal Server Error on DB error.
    """
    try:
        tracks = repo.list_all()
    except Exception as e:
        return jsonify({'error': f'Database error: {e}'}), 500

    if not tracks:
        return jsonify({"message": "The catalogue is empty."}), 200
    
    # Shorten the base64 string for display
    for track in tracks:
        if "audio_base64" in track and track["audio_base64"]:
            track["audio_base64"] = track["audio_base64"][:30] + "..."

    return jsonify(tracks), 200

@app.route('/tracks/<int:track_id>', methods=['DELETE'])
def delete_track(track_id):
    """
    Endpoint to delete a track from the catalogue by ID (S2).
    Returns:
      - 200 OK with a success message if deletion is successful.
      - 404 Not Found if no track exists with the provided ID.
      - 500 Internal Server Error on DB error.
    """
    try:
        rowcount = repo.delete(track_id)
    except Exception as e:
        return jsonify({'error': f'Database error: {e}'}), 500

    if rowcount == 0:
        return jsonify({'error': 'Track not found'}), 404

    return jsonify({'message': 'Track deleted'}), 200

if __name__ == '__main__':
    app.run(port=5000, debug=True)