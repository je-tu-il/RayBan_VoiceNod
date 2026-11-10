import unittest
import server

class TestRayBanVoiceNod(unittest.TestCase):
    def test_state(self):
        self.assertIn("is_recording", server.STATE)
        self.assertIn("last_transcript", server.STATE)

if __name__ == "__main__":
    unittest.main()
