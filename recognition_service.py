"""
Recognition Service for Shamzam
---------------------------------
This service handles audio file recognition using the AudD.io API.
It compares the recognised track against the catalogue.
"""

import os
from flask import Flask, request, jsonify
import requests
import sys

app = Flask(__name__)

# Load API token from environment variable
API_TOKEN = os.getenv("AUDD_KEY")  
if not API_TOKEN:
    print("Error: API key is not set! Please run `export AUDD_KEY=your_api_key` before starting the service.")
    sys.exit(1)

# Define the AudD.io API URL and Catalogue Service URL
AUDD_API_URL = "https://api.audd.io/"
CATALOGUE_SERVICE_URL = "http://127.0.0.1:5000/tracks"  

@app.route("/recognise", methods=["POST"])
def recognise_track():
    """
    Recognise an audio file using AudD.io and match it with the catalogue.
    Expects:
      - Multipart form-data with file in field 'file'
    Returns:
      - 200 OK with JSON: { "message": "Track found in catalogue", "track": <track_info> } if matched.
      - 404 Not Found if track is recognised but not in the catalogue.
      - 400 Bad Request for missing file or empty file.
      - 500 Internal Server Error on processing errors.
    """
    
    # Check for file in the request
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    # Save the file to a temporary directory
    temp_dir = "temp"
    temp_file_path = os.path.join(temp_dir, file.filename)
    try:
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir, exist_ok=True)
        file.save(temp_file_path)
    except Exception as e:
        return jsonify({"error": f"Failed to save file: {str(e)}"}), 500
    
    try:
        # Check if the uploaded file is empty.
        if os.path.getsize(temp_file_path) == 0:
            return jsonify({"error": "Uploaded file is empty"}), 400

        # Send the file to AudD.io for recognition
        with open(temp_file_path, "rb") as f:
            response = requests.post(
                AUDD_API_URL,
                files={"file": f},
                data={"api_token": API_TOKEN}
            )
        result = response.json()

        # Handle unsuccessful recognition
        if result.get("status") != "success" or not result.get("result"):
            return jsonify({"error": "Track not found"}), 404

        # Extract track information from the response
        track_info = result.get("result")
        artist = track_info.get("artist")
        title = track_info.get("title")
        if not artist or not title:
            return jsonify({"error": "Invalid response from AudD.io"}), 500

        # Check if the recognised track exists in the catalogue
        catalogue_response = requests.get(CATALOGUE_SERVICE_URL)
        if catalogue_response.status_code != 200:
            return jsonify({"error": "Failed to fetch catalogue"}), 500

        catalogue_tracks = catalogue_response.json()
        found_track = next((track for track in catalogue_tracks if track["title"] == title and track["artist"] == artist), None)

        if found_track:
            return jsonify({"message": "Track found in catalogue", "track": found_track}), 200
        else:
            return jsonify({"message": "Track recognised but not in catalogue", "recognised_track": {"title": title, "artist": artist}}), 404

    except Exception as e:
        return jsonify({"error": f"Internal Server Error: {str(e)}"}), 500

    finally:
        # Cleanup - Delete temp file after processing
        if os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception as cleanup_error:
                app.logger.error(f"Failed to remove temporary file {temp_file_path}: {str(cleanup_error)}")

if __name__ == "__main__":
    app.run(port=5001, debug=True)