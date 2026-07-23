import unittest
from io import BytesIO
import json
from unittest.mock import MagicMock
from catalogue_service import app, repo

class CatalogueServiceTestCase(unittest.TestCase):
    def setUp(self):
        # Create a test client for the Flask app.
        self.app = app.test_client()
        # Save original repository methods to restore later.
        self.original_insert = repo.insert
        self.original_list_all = repo.list_all
        self.original_delete = repo.delete

    def tearDown(self):
        # Restore original repository methods.
        repo.insert = self.original_insert
        repo.list_all = self.original_list_all
        repo.delete = self.original_delete

    # --- User Story S1: Adding a music track to the catalogue ---

    def test_add_track_happy_with_file(self):
        # Happy path: valid title, artist and a non-empty file.
        repo.insert = MagicMock(return_value=1)  # Simulate returning a track id.
        data = {
            'title': 'Test Song',
            'artist': 'Test Artist'
        }
        # Simulate an audio file upload.
        file_data = {
            'file': (BytesIO(b"dummy audio data"), 'test.wav')
        }
        response = self.app.post('/tracks', data={**data, **file_data}, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 201)
        res_json = json.loads(response.data)
        self.assertEqual(res_json.get('message'), 'Track added')
        self.assertEqual(res_json.get('track_id'), 1)

    def test_add_track_unhappy_missing_title(self):
        # Unhappy path 1: Missing title.
        data = {
            'artist': 'Test Artist'
        }
        response = self.app.post('/tracks', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)

    def test_add_track_unhappy_missing_artist(self):
        # Unhappy path 2: Missing artist.
        data = {
            'title': 'Test Song'
        }
        response = self.app.post('/tracks', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)

    def test_add_track_unhappy_empty_file(self):
        # Unhappy path 3: Provided file has an empty filename.
        data = {
            'title': 'Test Song',
            'artist': 'Test Artist'
        }
        file_data = {
            'file': (BytesIO(b"dummy audio data"), '')
        }
        response = self.app.post('/tracks', data={**data, **file_data}, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)

    # --- User Story S3: Listing music tracks in the catalogue ---

    def test_list_tracks_happy(self):
        # Happy path: catalogue contains tracks.
        sample_tracks = [
            {"title": "Song1", "artist": "Artist1", "audio_base64": "abcdef" * 10}
        ]
        repo.list_all = MagicMock(return_value=sample_tracks)
        response = self.app.get('/tracks')
        self.assertEqual(response.status_code, 200)
        res_json = json.loads(response.data)
        self.assertTrue(isinstance(res_json, list))
        self.assertEqual(res_json[0]['title'], 'Song1')

    def test_list_tracks_empty_catalogue(self):
        # Variant of happy path: empty catalogue.
        repo.list_all = MagicMock(return_value=[])
        response = self.app.get('/tracks')
        self.assertEqual(response.status_code, 200)
        res_json = json.loads(response.data)
        # The service returns a message when the catalogue is empty.
        self.assertIn('message', res_json)

    def test_list_tracks_unhappy_db_error(self):
        # Unhappy path: Database error during listing.
        repo.list_all = MagicMock(side_effect=Exception("DB Error"))
        response = self.app.get('/tracks')
        self.assertEqual(response.status_code, 500)

    # --- User Story S2: Removing a music track from the catalogue ---

    def test_delete_track_happy(self):
        # Happy path: Successfully delete an existing track.
        repo.delete = MagicMock(return_value=1)
        response = self.app.delete('/tracks/1')
        self.assertEqual(response.status_code, 200)
        res_json = json.loads(response.data)
        self.assertEqual(res_json.get('message'), 'Track deleted')

        # Verify that the track is no longer in the catalogue
        repo.list_all = MagicMock(return_value=[])  # Simulate empty catalogue
        list_response = self.app.get('/tracks')
        list_res_json = json.loads(list_response.data)
        self.assertIn('message', list_res_json) 

    def test_delete_track_unhappy_not_found(self):
        # Unhappy path 1: Attempt to delete a non-existent track.
        repo.delete = MagicMock(return_value=0)
        response = self.app.delete('/tracks/999')
        self.assertEqual(response.status_code, 404)

    def test_delete_track_unhappy_db_error(self):
        # Unhappy path 2: Database error during deletion.
        repo.delete = MagicMock(side_effect=Exception("DB Error"))
        response = self.app.delete('/tracks/1')
        self.assertEqual(response.status_code, 500)

if __name__ == '__main__':
    unittest.main()
    