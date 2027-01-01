import io
import json
import tempfile
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
import loc_search as loc


class SearchTest(unittest.TestCase):
    def setUp(self):
        self.url = loc.url_for('Vale & Harbour', 'papers', '1890/1892', 2)
        self.sample = {"results": [{"url": "https://www.loc.gov/item/1/", "title": "<script>"},
                                   {"url": "javascript:alert(1)"}], "pagination": {"total": 1, "of": 2}}

    def test_query(self):
        parsed = urlsplit(self.url)
        self.assertEqual(parsed.hostname, "www.loc.gov")
        self.assertEqual(parse_qs(parsed.query)["q"], ["Vale & Harbour"])
        self.assertIn("chronicling-america", parsed.path)
        with self.assertRaises(ValueError):
            loc.url_for(" ", dates="invalid")

    def test_export(self):
        records = loc.simplify(self.sample, self.url)
        self.assertEqual(len(records["records"]), 1)
        self.assertEqual((records["total"], records["pages"]), (2, 1))
        self.assertIn("&lt;script&gt;", loc.page(records))
        self.assertNotIn("javascript:", loc.page(records))

    @patch("loc_search.fetch")
    def test_cache(self, fetch):
        fetch.return_value = self.sample
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(RuntimeError):
                loc.search(self.url, root, offline=True)
            fetch.assert_not_called()
            first = loc.search(self.url, root)
            self.assertEqual(first, loc.search(self.url, root, offline=True))
            self.assertEqual(first, loc.search(self.url, root))
            fetch.assert_called_once()
            with patch('loc_search.time.sleep') as sleep:
                loc.search(self.url, root, refresh=True)
                self.assertGreater(sleep.call_args.args[0], 4)

    @patch("urllib.request.build_opener")
    def test_stop(self, build):
        for status in (403, 429, 503):
            build.return_value.open.reset_mock()
            build.return_value.open.side_effect = HTTPError(self.url, status, "", Message(), None)
            with self.assertRaisesRegex(RuntimeError, str(status)):
                loc.fetch(self.url)
            build.return_value.open.assert_called_once()

    @patch("urllib.request.build_opener")
    def test_response(self, build):
        body = io.BytesIO(json.dumps(self.sample).encode())
        body.headers = Message()
        body.headers["Content-Type"] = "application/json"
        build.return_value.open.return_value = body
        with patch.dict("os.environ", {loc.AGENT_ENV: "private-value"}):
            self.assertEqual(loc.fetch(self.url), self.sample)
        request = build.return_value.open.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), "private-value")
        self.assertNotIn("private-value", request.full_url)
        body = io.BytesIO(b"<html>challenge</html>")
        body.headers = Message()
        build.return_value.open.return_value = body
        with self.assertRaises(RuntimeError):
            loc.fetch(self.url)

    @patch("urllib.request.build_opener")
    def test_invalid_identifier_stays_private(self, build):
        with patch.dict("os.environ", {loc.AGENT_ENV: "private-value\r\n"}):
            with self.assertRaises(ValueError) as caught:
                loc.fetch(self.url)
        self.assertNotIn("private-value", str(caught.exception))
        build.assert_not_called()
