import unittest

from scripts.build_title_english_youtube import english_localized_title


class EnglishLocalizedTitleTests(unittest.TestCase):
    def test_accepts_explicit_generic_english_localization(self):
        video = {
            "localizations": {
                "ja": {"title": "唱"},
                "en": {"title": "Show"},
            },
            "snippet": {"localized": {"title": "Show"}},
        }
        self.assertEqual(english_localized_title(video, "唱"), "Show")

    def test_prefers_generic_english_over_regional_variant(self):
        video = {
            "localizations": {
                "en-GB": {"title": "British title"},
                "en-US": {"title": "American title"},
                "en": {"title": "English title"},
            }
        }
        self.assertEqual(english_localized_title(video, "日本語"), "English title")

    def test_accepts_english_regional_localization(self):
        video = {"localizations": {"en-US": {"title": "Localized title"}}}
        self.assertEqual(english_localized_title(video, "日本語"), "Localized title")

    def test_does_not_use_snippet_localized_fallback(self):
        video = {
            "snippet": {"localized": {"title": "English-looking fallback"}},
            "localizations": {"ja": {"title": "日本語"}},
        }
        self.assertEqual(english_localized_title(video, "日本語"), "")

    def test_rejects_localization_identical_to_original(self):
        video = {"localizations": {"en": {"title": "唱"}}}
        self.assertEqual(english_localized_title(video, "唱"), "")

    def test_ignores_non_english_localizations(self):
        video = {
            "localizations": {
                "ja": {"title": "唱"},
                "fr": {"title": "Chant"},
            }
        }
        self.assertEqual(english_localized_title(video, "唱"), "")

    def test_handles_missing_or_malformed_localizations(self):
        self.assertEqual(english_localized_title({}, "唱"), "")
        self.assertEqual(
            english_localized_title({"localizations": ["en"]}, "唱"),
            "",
        )


if __name__ == "__main__":
    unittest.main()
