import os
os.environ.setdefault("DB_PATH", ":memory:")
import unittest
import test_promo  # installs aiogram test doubles when needed
import ai_persona
import ai_brain
from db import get_setting, set_setting


class PersonaParsingTests(unittest.TestCase):
    def test_bengali_name_variants(self):
        cases = {
            "আজ থেকে তোমার নাম মাস্টার জন": "মাস্টার জন",
            "এখন থেকে তোমার নাম হবে মাস্টার জন": "মাস্টার জন",
            "নিজের নাম মাস্টার জন রাখো": "মাস্টার জন",
            "নাম মাস্টার জন": "মাস্টার জন",
            "এখন থেকে তোমাকে মাস্টার জন বলে ডাকব": "মাস্টার জন",
            "তোমার নাম কী হবে জানো? মাস্টার জন": "মাস্টার জন",
            "তোমার নাম পরিবর্তন করে মাস্টার জন করো": "মাস্টার জন",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(ai_persona._extract_name(raw), expected)

    def test_english_name_variants(self):
        self.assertEqual(ai_persona._extract_name("change your name to Master John"), "Master John")

    def test_non_name_instructions_are_not_mistaken_for_name(self):
        self.assertIsNone(ai_persona._extract_name("এখন থেকে সংক্ষেপে বাংলায় উত্তর দেবে"))

    def test_saved_name_changes_local_greeting(self):
        previous = get_setting("ai_persona_name")
        try:
            set_setting("ai_persona_name", "মাস্টার জন")
            self.assertIn("মাস্টার জন", ai_brain.get_ai_reply(918273, "হ্যালো"))
        finally:
            if previous is None:
                from db import db
                db.execute("DELETE FROM settings WHERE key='ai_persona_name'")
            else:
                set_setting("ai_persona_name", previous)


if __name__ == "__main__":
    unittest.main()
