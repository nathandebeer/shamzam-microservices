import unittest
from io import BytesIO
import json
from unittest.mock import patch, MagicMock
from recognition_service import app

class RecognitionServiceTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()

    def test_recognise_track_happy_found(self):
        # Happy path: valid file, successful recognition and track is found in catalogue.
        dummy_audio = BytesIO(b"non-empty audio data")
        dummy_audio.seek(0)

        # Simulate a successful response from AudD.io API.
        fake_audd_response = MagicMock()
        fake_audd_response.json.return_value = {
            "status": "success",
            "result": {"artist": "Test Artist", "title": "Test Song"}
        }
        # Simulate a successful catalogue service GET response with a matching track.
        fake_catalogue_response = MagicMock()
        fake_catalogue_response.status_code = 200
        fake_catalogue_response.json.return_value = [
            {"title": "Test Song", "artist": "Test Artist", "audio_base64": "abc..."}
        ]
        with patch('recognition_service.requests.post', return_value=fake_audd_response), \
             patch('recognition_service.requests.get', return_value=fake_catalogue_response), \
             patch('os.path.getsize', return_value=100):
            response = self.app.post('/recognise', data={'file': (dummy_audio, 'test.mp3')},
                                     content_type='multipart/form-data')
            self.assertEqual(response.status_code, 200)
            res_json = json.loads(response.data)
            self.assertEqual(res_json.get('message'), 'Track found in catalogue')

    def test_recognise_track_unhappy_missing_file(self):
        # Unhappy path 1: No file uploaded.
        response = self.app.post('/recognise', data={}, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        res_json = json.loads(response.data)
        self.assertIn('error', res_json)

    def test_recognise_track_unhappy_empty_filename(self):
        # Unhappy path 2: File provided with an empty filename.
        dummy_audio = BytesIO(b"non-empty audio data")
        response = self.app.post('/recognise', data={'file': (dummy_audio, '')},
                                 content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        res_json = json.loads(response.data)
        self.assertIn('error', res_json)

    def test_recognise_track_unhappy_audd_failure(self):
        # Unhappy path 3: AudD API returns an unsuccessful response.
        dummy_audio = BytesIO(b"non-empty audio data")
        fake_audd_response = MagicMock()
        fake_audd_response.json.return_value = {
            "status": "error",
            "result": None
        }
        with patch('recognition_service.requests.post', return_value=fake_audd_response), \
             patch('os.path.getsize', return_value=100):
            response = self.app.post('/recognise', data={'file': (dummy_audio, 'test.mp3')},
                                     content_type='multipart/form-data')
            self.assertEqual(response.status_code, 404)
            res_json = json.loads(response.data)
            self.assertIn('error', res_json)
            self.assertEqual(res_json.get('error'), 'Track not found')

if __name__ == '__main__':
    unittest.main()