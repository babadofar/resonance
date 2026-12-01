"""Tests for the corpus authoring tools.

Run: python3 -I -m unittest discover -s tools/corpus -v
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_greek  # noqa: E402
import extract_fairbanks  # noqa: E402
import new_fragment  # noqa: E402


class CheckGreekTest(unittest.TestCase):
    def check(self, text):
        return check_greek.check_text(text, "t", strict=True)

    def test_clean_text_passes(self):
        self.assertEqual(self.check("οὐκ ἐμεῦ ἀλλὰ τοῦ λόγου ἀκούσαντας ὁμολογέειν σοφόν ἐστι, ἓν πάντα εἶναι."), [])

    def test_editorial_signs_pass(self):
        self.assertEqual(self.check("ἔνθα †δεόντι† ἐπανίστασθαι [καὶ συνεργοὺς] τῶν δ’ ἐόντος·"), [])

    def test_latin_o_in_greek_word(self):
        problems = self.check("λoγος")  # Latin small o
        self.assertTrue(any("look-alike" in p for p in problems), problems)

    def test_oxia_is_not_nfc(self):
        problems = self.check("σοφόν")  # omicron with oxia instead of tonos
        self.assertTrue(any("not NFC" in p for p in problems), problems)

    def test_sigma_forms(self):
        self.assertTrue(any("medial sigma" in p for p in self.check("λόγοσ")))
        self.assertTrue(any("final sigma" in p for p in self.check("λόςγος")))

    def test_digits_flagged_in_greek_text(self):
        self.assertTrue(any("unexpected" in p for p in self.check("βορβόρῳ 54. χαίρειν")))

    def test_placeholder_skipped(self):
        self.assertEqual(self.check("[PLACEHOLDER] Not yet transcribed."), [])


class ExtractHelpersTest(unittest.TestCase):
    def test_numbers(self):
        for s, n in [("1. x", "1"), ("41-42. x", "41-42"), ("130a. x", "130a")]:
            self.assertEqual(extract_fairbanks.NUM.match(s).group(1), n)

    def test_cross_references(self):
        for s, (a, b) in [("56 = 45.", ("56", "45")), ("(56. Identical with 45.)", ("56", "45")),
                          ("126 = 130b.", ("126", "130b"))]:
            m = extract_fairbanks.XREF.match(s)
            self.assertEqual((m.group(1), m.group(2)), (a, b))

    def test_page_tokens(self):
        text, first, last = extract_fairbanks.split_page_tokens("a {{page:31}} b", "30")
        self.assertEqual((text, first, last), ("a b", "30", "31"))

    def test_footnote_tokens(self):
        text, fns = extract_fairbanks.take_footnotes("{{fn:30}} ὧραι", {"30": "note"})
        self.assertEqual((text.strip(), fns), ("ὧραι", ["note"]))


class NewFragmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(new_fragment.SNAPSHOT, encoding="utf-8") as f:
            cls.snapshot = json.load(f)

    def frag(self, n):
        return next(x for x in self.snapshot["fragments"] if x["fairbanks_number"] == n)

    def test_record_is_draft_and_keeps_text_verbatim(self):
        frag = self.frag("1")
        rec = new_fragment.build(self.snapshot, frag, "her-9999", None, "2026-12-01")
        self.assertEqual(rec["review"]["status"], "draft")
        self.assertEqual(rec["greek"]["text"], frag["greek"]["text"])
        self.assertEqual(rec["translations"][0]["text"], frag["translation"]["text"])
        self.assertIsNone(rec["references"]["dk"])
        self.assertIsNone(rec["references"]["kahn"])

    def test_commentary_is_never_copied(self):
        frag = self.frag("1")
        rec = new_fragment.build(self.snapshot, frag, "her-9999", None, "2026-12-01")
        dumped = json.dumps(rec, ensure_ascii=False)
        for c in frag["commentary"]:
            self.assertNotIn(c, dumped)

    def test_lettered_numbers_get_no_bywater_reference(self):
        rec = new_fragment.build(self.snapshot, self.frag("130a"), "her-9999", None, "2026-12-01")
        self.assertEqual([r["system"] for r in rec["references"]["other"]], ["Fairbanks 1898"])

    def test_snapshot_greek_is_clean_except_flagged(self):
        for frag in self.snapshot["fragments"]:
            if "greek" in frag and not frag.get("transcription_flags"):
                self.assertEqual(check_greek.check_text(frag["greek"]["text"], frag["fairbanks_number"], strict=False), [],
                                 frag["fairbanks_number"])


if __name__ == "__main__":
    unittest.main()
