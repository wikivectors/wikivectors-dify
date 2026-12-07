"""Offline tests for the shared client. Run from the plugin folder:
python -m unittest discover -s tests -t ."""

import unittest
from unittest import mock

import requests

from tools import wv


def resp(status, body):
    r = mock.Mock()
    r.status_code = status
    if body is None:
        r.json.side_effect = ValueError("no json")
    else:
        r.json.return_value = body
    return r


class CallTests(unittest.TestCase):
    def test_sends_key_only_in_header(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"results": []})) as req:
            wv.search("wv_live_secret", "cats", limit=99)
        args, kwargs = req.call_args
        self.assertEqual(args, ("POST", "https://wikivectors.com/v1/search"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer wv_live_secret")
        self.assertEqual(kwargs["json"], {"query": "cats", "limit": 20})  # clamped to the API's 1..20
        self.assertNotIn("wv_live_secret", repr(kwargs["json"]))

    def test_api_error_message_is_passed_on(self):
        body = {"error": {"code": "invalid_api_key", "message": "That API key is not valid."}}
        with mock.patch.object(wv.requests, "request", return_value=resp(401, body)):
            with self.assertRaises(wv.WikiVectorsError) as cm:
                wv.answer("wv_live_bad", "x")
        self.assertEqual(cm.exception.code, "invalid_api_key")
        self.assertEqual(str(cm.exception), "That API key is not valid.")

    def test_non_json_error(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(502, None)):
            with self.assertRaises(wv.WikiVectorsError) as cm:
                wv.page("k", "Paris")
        self.assertEqual(cm.exception.code, "http_502")

    def test_network_error_hides_details(self):
        boom = requests.ConnectionError("https://wikivectors.com key=wv_live_secret")
        with mock.patch.object(wv.requests, "request", side_effect=boom):
            with self.assertRaises(wv.WikiVectorsError) as cm:
                wv.facts("wv_live_secret", "Paris")
        self.assertNotIn("wv_live_secret", str(cm.exception))

    def test_missing_key(self):
        with self.assertRaises(wv.WikiVectorsError) as cm:
            wv.search("", "cats")
        self.assertEqual(cm.exception.code, "missing_api_key")

    def test_facts_title_is_escaped(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"found": False})) as req:
            wv.facts("k", "AC/DC")
        self.assertEqual(req.call_args[0][1], "https://wikivectors.com/v1/pages/AC%2FDC/facts")

    def test_page_full_flag(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"pages": []})) as req:
            wv.page("k", "Paris", full=True)
        self.assertEqual(req.call_args[1]["json"], {"titles": ["Paris"], "full": True})


class FormatTests(unittest.TestCase):
    def test_search_cites_permalink(self):
        text = wv.format_search({"results": [{
            "title": "Rayleigh scattering", "section": "Cause", "text": "Blue light scatters more.",
            "permalink": "https://en.wikipedia.org/w/index.php?oldid=1", "license": "CC BY-SA 4.0"}]})
        self.assertIn("[1] Rayleigh scattering > Cause", text)
        self.assertIn("oldid=1", text)
        self.assertIn("CC BY-SA 4.0", text)

    def test_search_empty(self):
        self.assertEqual(wv.format_search({"results": []}), "No Wikipedia paragraphs matched.")

    def test_answer_and_no_answer(self):
        ok = wv.format_answer({"answered": True, "answer": "Bram Stoker", "detail": "Bram Stoker wrote it [1].",
                               "sources": [{"ref": 1, "title": "Bram Stoker", "permalink": "P"}]})
        self.assertIn("Bram Stoker wrote it [1].", ok)
        self.assertIn("[1] Bram Stoker: P", ok)
        no = wv.format_answer({"answered": False, "no_answer_reason": "Weak fit."})
        self.assertEqual(no, "No answer. Weak fit.")

    def test_page_not_found(self):
        self.assertIn("No Wikipedia page", wv.format_page({"pages": [{"query": "Qwz", "found": False}]}))

    def test_full_page_groups_sections(self):
        text = wv.format_page({"pages": [{"found": True, "title": "T", "permalink": "P", "passages": [
            {"section": "", "text": "Lead."}, {"section": "Life", "text": "A."}, {"section": "Life", "text": "B."}]}]})
        self.assertEqual(text.count("## Life"), 1)
        self.assertLess(text.index("Lead."), text.index("## Life"))

    def test_facts(self):
        text = wv.format_facts({"found": True, "title": "Barack Obama", "permalink": "P", "infobox": {"facts": [
            {"section": "Personal details", "label": "Born", "value": "August 4, 1961"}]}})
        self.assertIn("- Personal details / Born: August 4, 1961", text)
        self.assertIn("Source: P", text)


if __name__ == "__main__":
    unittest.main()
