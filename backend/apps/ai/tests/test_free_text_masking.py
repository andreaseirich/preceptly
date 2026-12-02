"""Erweiterte Maskierung für Freitext und PDF. Alle Angaben sind erfunden."""

from django.test import SimpleTestCase

from apps.ai.utils_safety import redact_free_text

NAMES = ["Mia Beispiel", "Mia", "Beispiel"]


class FreeTextMaskingTest(SimpleTestCase):
    def red(self, text, **kwargs):
        return redact_free_text(text, NAMES, **kwargs)

    def test_possessive_forms_of_the_name(self):
        for text in ("Mias Heft", "Mia’s book", "MIA braucht Hilfe"):
            self.assertNotIn("mia", self.red(text).lower())

    def test_other_students_only_in_stored_capitalisation(self):
        result = self.red("Tom hilft. Datei max. 5 MB.", other_names=["Tom Muster", "Tom", "Max"])
        self.assertNotIn("Tom", result)
        self.assertIn("max. 5 MB", result)

    def test_known_values(self):
        self.assertNotIn(
            "Gymnasium Musterstadt",
            self.red("geht aufs Gymnasium Musterstadt", known_values=["Gymnasium Musterstadt"]),
        )

    def test_labelled_lines(self):
        result = self.red("Diagnose: Dyskalkulie\nMutter: Sandra Muster\nAufgabe 1: Rechne.")
        self.assertNotIn("Dyskalkulie", result)
        self.assertNotIn("Sandra", result)
        self.assertIn("Aufgabe 1: Rechne.", result)

    def test_birth_date_only_when_marked(self):
        self.assertNotIn("03.04.2012", self.red("geb. 03.04.2012"))
        self.assertIn("03.04.2012", self.red("Test am 03.04.2012"))

    def test_addresses(self):
        for text in (
            "wohnt Hauptstraße 5",
            "Berliner Str. 12a, 49000 Musterstadt",
            "Am Ahornweg 3, 49000 Musterstadt",
        ):
            self.assertIn("[REDACTED]", self.red(text), text)

    def test_worksheet_content_survives(self):
        text = "Lösungsweg 2: 10000 Äpfel, Aufgabe 150 200 300, Spielplatz 4"
        self.assertEqual(self.red(text), text)

    def test_what_is_still_not_recognised(self):
        # Bekannte Grenzen, so auch auf /ai-data/ beschrieben: keine Anonymisierung.
        text = "Mimi und Oma Erika, Legasthenie"
        self.assertEqual(self.red(text), text)
