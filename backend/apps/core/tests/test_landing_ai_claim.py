"""Was Preceptly über die KI-Stundenplanung sagt, muss zu dem passen, was tatsächlich passiert.

Das Sprachmodell läuft auf eigener Hardware in Deutschland, Anwendung und Datenbank liegen bei Railway (USA). Ersetzt
werden nur bestimmte bekannte Angaben. Keine Seite darf behaupten, es gingen keine personenbezogenen Daten an die KI.
"""

from django.test import TestCase


class LandingAiClaimTest(TestCase):
    def page(self, path, lang):
        response = self.client.get(path, HTTP_ACCEPT_LANGUAGE=lang)
        self.assertEqual(response.status_code, 200, path)
        return response.content.decode()

    def test_the_landing_page_states_the_limits_german(self):
        html = self.page("/", "de")

        self.assertIn("KI auf eigener Hardware", html)
        self.assertIn("läuft auf eigener Hardware in Deutschland", html)
        self.assertIn("Bestimmte bekannte personenbezogene Angaben", html)
        self.assertIn("Bitte gib keine vertraulichen oder personenbezogenen Informationen", html)
        self.assertIn("/ai-data/", html)

    def test_the_landing_page_states_the_limits_english(self):
        html = self.page("/", "en")

        self.assertIn("AI on our own hardware", html)
        self.assertIn("Certain known personal details are replaced", html)
        self.assertIn("Please do not enter confidential or personal information", html)

    def test_no_public_page_promises_more_than_that(self):
        verboten = (
            "bleiben lokal",
            "stays on your device",
            "KI ohne personenbezogene Daten",
            "AI without personal data",
            "Namen und Kontaktdaten werden vorher entfernt",
            "names and contact details are removed first",
        )
        for path in ("/", "/faq/", "/ai-data/"):
            for lang in ("de", "en"):
                html = self.page(path, lang)
                for satz in verboten:
                    with self.subTest(seite=path, sprache=lang, satz=satz):
                        self.assertNotIn(satz, html)

    def test_the_details_page_names_railway_the_location_and_the_limits(self):
        for lang, satz in (("de", "keine Anonymisierung"), ("en", "not anonymisation")):
            html = self.page("/ai-data/", lang)
            self.assertIn("Railway", html)
            self.assertIn("Qwen 2.5", html)
            self.assertIn(satz, html.replace("<strong>", "").replace("</strong>", ""))
        self.assertIn("Region USA", self.page("/ai-data/", "de"))
        self.assertIn("region US East", self.page("/ai-data/", "en"))

    def test_the_privacy_policy_says_the_same_about_the_hardware(self):
        # Wird einer der beiden Texte geändert, soll der andere nicht stillschweigend widersprechen.
        self.assertIn("eigener Hardware in Deutschland", self.page("/legal/privacy/", "de"))
        self.assertIn("own hardware in Germany", self.page("/legal/privacy/", "en"))
