"""Regression tests for portable, read-only E-RNA JSON artifact checks."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_bundle import digest, digest_json_portable


class JsonDigestPortabilityTests(unittest.TestCase):
    def test_lf_and_crlf_produce_same_json_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "prediction.json"
            lf = b'{"attempt_1":[[1,2]]}\n'
            expected = hashlib.sha256(lf).hexdigest()
            path.write_bytes(lf)
            self.assertEqual(digest(path), expected)
            self.assertEqual(digest_json_portable(path), expected)
            path.write_bytes(lf.replace(b"\n", b"\r\n"))
            self.assertNotEqual(digest(path), expected)
            self.assertEqual(digest_json_portable(path), expected)

    def test_prediction_content_change_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "prediction.json"
            original = hashlib.sha256(b'{"attempt_1":[[1,2]]}\n').hexdigest()
            path.write_bytes(b'{"attempt_1":[[1,3]]}\r\n')
            self.assertNotEqual(digest_json_portable(path), original)

    def test_source_files_still_use_exact_byte_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "source.py"
            path.write_bytes(b"print('ok')\n")
            original_hash = digest(path)
            path.write_bytes(b"print('ok')\r\n")
            self.assertNotEqual(digest(path), original_hash)


if __name__ == "__main__":
    unittest.main()
