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

    def test_checks_lines_and_timeout(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"checks": [], "answered": 0})) as req:
            wv.checks("wv_live_secret", "Ada Lovelace was born in 1815\n\nShe died in 1860\n", check_type="yes_no")
        args, kwargs = req.call_args
        self.assertEqual(args, ("POST", "https://wikivectors.com/v1/answer"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer wv_live_secret")
        self.assertEqual(kwargs["json"], {
            "checks": [
                {"question": "Ada Lovelace was born in 1815", "type": "yes_no"},
                {"question": "She died in 1860", "type": "yes_no"},
            ]
        })
        self.assertGreaterEqual(kwargs["timeout"], 72)

    def test_checks_choice_options(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"checks": []})) as req:
            wv.checks("k", "Is Pluto a planet?", check_type="choice", options="Planet, Dwarf planet, Star")
        self.assertEqual(req.call_args[1]["json"], {
            "checks": [{"question": "Is Pluto a planet?", "type": "choice", "options": ["Planet", "Dwarf planet", "Star"]}]
        })

    def test_checks_json_mixed(self):
        raw = '[{"name": "born", "question": "What year was Ada Lovelace born?", "type": "number"}, "Ada Lovelace wrote poetry"]'
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"checks": []})) as req:
            wv.checks("k", raw, check_type="yes_no")
        self.assertEqual(req.call_args[1]["json"], {
            "checks": [
                {"name": "born", "question": "What year was Ada Lovelace born?", "type": "number"},
                {"question": "Ada Lovelace wrote poetry", "type": "yes_no"},
            ]
        })

    def test_checks_validation(self):
        with self.assertRaises(wv.WikiVectorsError):
            wv.checks("k", "   \n  ")
        eleven = "\n".join(f"Claim {i}" for i in range(11))
        with self.assertRaises(wv.WikiVectorsError):
            wv.checks("k", eleven)
        with self.assertRaises(wv.WikiVectorsError):
            wv.checks("k", "[not valid json")
        with self.assertRaises(wv.WikiVectorsError):
            wv.checks("k", "Is Pluto a planet?", check_type="choice", options="OnlyOne")

    def test_tables_escaped_and_table_param(self):
        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"found": True, "tables": []})) as req:
            wv.tables("k", "AC/DC")
        self.assertEqual(req.call_args[0], ("GET", "https://wikivectors.com/v1/pages/AC%2FDC/tables"))

        with mock.patch.object(wv.requests, "request", return_value=resp(200, {"found": True, "tables": []})) as req:
            wv.tables("k", "List of tallest buildings", table=2)
        self.assertEqual(
            req.call_args[0],
            ("GET", "https://wikivectors.com/v1/pages/List%20of%20tallest%20buildings/tables?table=2"),
        )

    def test_tables_rejects_bad_table_number(self):
        with self.assertRaises(wv.WikiVectorsError):
            wv.tables("k", "Paris", table=0)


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

    def test_format_checks(self):
        text = wv.format_checks({
            "answered": 2,
            "checks": [
                {
                    "name": "born",
                    "question": "Ada Lovelace was born in 1815",
                    "type": "yes_no",
                    "answered": True,
                    "value": True,
                    "detail": "Ada Lovelace was born on 10 December 1815 [1].",
                    "sources": [{"ref": 1, "title": "Ada Lovelace", "permalink": "https://en.wikipedia.org/w/index.php?oldid=1"}],
                },
                {
                    "name": "height",
                    "question": "How tall is the Eiffel Tower in metres?",
                    "type": "number",
                    "answered": True,
                    "value": 330,
                    "answer": "330 metres",
                    "sources": [{"ref": 1, "title": "Eiffel Tower", "permalink": "https://en.wikipedia.org/w/index.php?oldid=2"}],
                },
                {
                    "name": "unknown",
                    "question": "Who won the 2099 World Cup?",
                    "type": "text",
                    "answered": False,
                    "no_answer_reason": "Future event.",
                    "sources": [],
                },
            ],
        })
        self.assertIn("Answered 2 of 3 checks:", text)
        self.assertIn("born: True", text)
        self.assertIn("oldid=1", text)
        self.assertIn("height: 330", text)
        self.assertIn("unknown: No answer. Future event.", text)

    def test_format_checks_empty(self):
        self.assertEqual(wv.format_checks({"checks": []}), "No checks returned.")

    def test_format_tables(self):
        data = {
            "found": True,
            "status": "ok",
            "title": "Tallest buildings",
            "permalink": "https://en.wikipedia.org/w/index.php?oldid=9",
            "license": "CC BY-SA 4.0",
            "tables": [{
                "index": 1,
                "section": "Ranking",
                "caption": "Top 2",
                "columns": ["Rank", "Name", "Height"],
                "rows": [
                    ["1", "Burj\nKhalifa", "828 m"],
                    ["2", "Merdeka 118", "679 m"],
                    ["3", "Shanghai Tower", "632 m"],
                ],
                "rows_total": 3,
                "notes": ["Heights include spires."],
            }],
        }
        text = wv.format_tables(data, max_rows=2)
        self.assertIn("Table 1 (Ranking: Top 2), 3 rows", text)
        self.assertIn("Rank | Name | Height", text)
        self.assertIn("1 | Burj / Khalifa | 828 m", text)
        self.assertIn("2 | Merdeka 118 | 679 m", text)
        self.assertNotIn("Shanghai Tower", text)
        self.assertIn("(showing 2 of 3 rows)", text)
        self.assertIn("Note: Heights include spires.", text)
        self.assertIn("Source: https://en.wikipedia.org/w/index.php?oldid=9", text)

    def test_format_tables_edge_cases(self):
        self.assertIn("No Wikipedia page", wv.format_tables({"found": False, "query": "Qwz"}))
        self.assertIn("still reading its tables", wv.format_tables({"found": True, "status": "pending", "title": "Paris"}))
        no_tables = wv.format_tables({"found": True, "status": "none", "title": "Paris", "tables": [], "permalink": "P"})
        self.assertIn("Paris has no data tables.", no_tables)
        self.assertIn("Source: P", no_tables)


if __name__ == "__main__":
    unittest.main()
