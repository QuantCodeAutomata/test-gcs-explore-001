"""Unit tests for list_gcs_bucket using mocked GCS client."""

import sys
import unittest
from io import StringIO
from unittest.mock import MagicMock, patch


def _make_mock_gcs(prefixes, blob_names):
    """Build a minimal google.cloud.storage mock."""
    def mock_blob(name):
        b = MagicMock(spec_set=["name"])
        b.name = name
        return b

    def list_blobs(bucket_name, delimiter=None):
        iterator = MagicMock()
        iterator.__iter__ = MagicMock(
            return_value=iter(mock_blob(n) for n in blob_names)
        )
        iterator.prefixes = prefixes
        return iterator

    mock_client_instance = MagicMock()
    mock_client_instance.list_blobs.side_effect = list_blobs

    mock_storage = MagicMock()
    mock_storage.Client.return_value = mock_client_instance
    return mock_storage


class TestListTopLevel(unittest.TestCase):
    def _run(self, prefixes, blob_names):
        mock_storage = _make_mock_gcs(prefixes, blob_names)
        with patch.dict("sys.modules", {"google.cloud.storage": mock_storage}):
            if "list_gcs_bucket" in sys.modules:
                del sys.modules["list_gcs_bucket"]
            import list_gcs_bucket

            buf = StringIO()
            with patch("sys.stdout", buf):
                list_gcs_bucket.list_top_level("test-bucket")
        return buf.getvalue()

    def test_gcs_test_ok_always_printed(self):
        out = self._run([], [])
        self.assertIn("GCS_TEST_OK", out)

    def test_prefixes_listed(self):
        out = self._run(["data/", "logs/"], [])
        self.assertIn("gs://test-bucket/data/", out)
        self.assertIn("gs://test-bucket/logs/", out)

    def test_files_listed(self):
        mock_storage = _make_mock_gcs([], ["README.txt"])
        with patch.dict("sys.modules", {"google.cloud.storage": mock_storage}):
            if "list_gcs_bucket" in sys.modules:
                del sys.modules["list_gcs_bucket"]
            import list_gcs_bucket

            buf = StringIO()
            with patch("sys.stdout", buf):
                list_gcs_bucket.list_top_level("test-bucket")
        out = buf.getvalue()
        self.assertIn("gs://test-bucket/README.txt", out)

    def test_empty_bucket(self):
        out = self._run([], [])
        self.assertIn("(none)", out)
        self.assertIn("GCS_TEST_OK", out)


if __name__ == "__main__":
    unittest.main()
