# Shamzam Microservices Project

Shamzam is a Shazam-inspired music recognition platform built using a microservices architecture. The project consists of a Catalogue Service for managing music tracks and a Recognition Service that identifies music fragments using the AudD.io API and matches them against tracks stored in the catalogue.


## Overview

Shamzam is designed to:
- **Catalogue Service**: Manage a database of music tracks (with title, artist, and optional audio file encoded in base64).  
- **Recognition Service**: Accept an audio file, use the AudD.io API to recognise the music, and then check the Catalogue Service to determine if the recognised track is already stored.

## Tech Stack

- Python
- Flask
- SQLite
- REST APIs
- AudD.io API
- Requests
- unittest

## Features

- Add music tracks to a catalogue
- Remove tracks from the catalogue
- View all catalogue entries
- Recognise music fragments using AudD.io
- Match recognised tracks against stored catalogue records
- SQLite-backed persistence
- Microservice-to-microservice communication via REST APIs

## Architecture

The project follows a microservices approach with the following services:

- **Catalogue Service (Port 5000)**:  
  - **POST /tracks**: Adds a new track to the catalogue.
  - **GET /tracks**: Lists all tracks in the catalogue.
  - **DELETE /tracks/&lt;track_id&gt;**: Deletes a track from the catalogue by ID.

- **Recognition Service (Port 5001)**:  
  - **POST /recognise**: Receives an audio file, uses the AudD.io API to recognise it, and checks the catalogue for a match.  
    - Returns:
        - `200 OK` → If track is found.
        - `404 Not Found` → If track is not found.
        - `400 Bad Request` → If the file is missing or invalid.
        - `500 Internal Server Error` → If there is a processing error.

These services communicate via RESTful APIs. The Recognition Service calls the Catalogue Service to retrieve track information.

## Installation

### Prerequisites

- Python 3.9 or later
- [Flask](https://flask.palletsprojects.com/)
- [Requests](https://docs.python-requests.org/)

### Setup

1. **It is recommended to create and activate a virtual environment with:**
   ```sh
    python -m venv shamzam_env
    source shamzam_env/bin/activate # On Windows: shamzam_env\Scripts\activate
    ```
    or
    ```sh
    conda create --name shamzam python=3.9
    conda activate shamzam
    ```
2. **Install dependencies using requirements.txt:**
    ```sh
    pip install -r requirements.txt
    ```
3. **Set up the AudD.io API key:**
    Run the following command in the terminal:
    ```sh
    export AUDD_KEY="your_api_key_here"  # On Windows: set AUDD_KEY=your_api_key_here
    ```
    Replace `your_api_key_here` with your AudD.io API key. (Can be found at [AudD.io](https://audd.io/))

## Running the Services

1. **Start the Catalogue Service:**

    Open a terminal and run:
    ```sh
    python catalogue_service.py
    ```

    This service handles operations such as adding, listing, and deleting tracks.

2. **Start the Recognition Service:**

    Open another terminal and run:
    ```sh
    python recognition_service.py
    ```

    This service processes audio files, uses an external API (like AudD.io) for recognition, and then checks the catalogue for a match.

    (Ensure that you activate the virtual environment and set the AudD.io API key before running the services)

## Usage
Once both services are running, you can interact with them using `curl`.

Open a new terminal window to run the following commands:

### **1. Add a Track with a File:**
```sh
curl -X POST http://127.0.0.1:5000/tracks -H "Content-Type: multipart/form-data" -F "title=<TITLE>" -F "artist=<ARTIST>" -F "file=@<AUDIO_FILE_PATH>" # Replace <TITLE>, <ARTIST>, and <AUDIO_FILE_PATH> with the track details
```
Example:

```sh
curl -X POST http://127.0.0.1:5000/tracks -H "Content-Type: multipart/form-data" -F "title=Blinding Lights" -F "artist=The Weeknd" -F "file=@blinding_lights.wav"
```

### **2. Remove a Track:**
```sh
curl -X DELETE http://127.0.0.1:5000/tracks/<TRACK_ID> # Replace <TRACK_ID> with the track ID
```

### **3. List Tracks:**
```sh
curl -X GET http://127.0.0.1:5000/tracks
```

### **4. Recognise a Track:**
```sh
curl -X POST http://127.0.0.1:5001/recognise -F "file=@<AUDIO_FILE_PATH>" # Replace <AUDIO_FILE_PATH> with the path to the audio file
```
Example:

```sh
curl -X POST http://127.0.0.1:5001/recognise -F "file=@blinding_lights.wav"
```

## Testing
To run all of the tests, use the following command (Ensure virtual environment is activated and API key is set):
```sh
python -m unittest discover tests
```
Or run a specific test file, run either of the following commands:
```sh
python -m unittest tests/test_catalogue.py
python -m unittest tests/test_recognition.py
```

## Troubleshooting

### Flask Server Not Responding
If you receive `404 Not Found` when making requests:
- Ensure both services are **running in separate terminals**.
- Use `127.0.0.1` instead of `localhost` in `curl` commands.
- Check if Flask is running on port `5000` or `5001`:
  ```sh
  lsof -i :5000  # Check for Catalogue Service
  lsof -i :5001  # Check for Recognition Service
  ```