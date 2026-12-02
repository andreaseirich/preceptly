"""
Preview before sending: only the shown and confirmed text reaches the model.
All data here is invented.
"""

import io
from datetime import date, time
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from reportlab.pdfgen import canvas

from apps.ai.client import LLMServiceUnavailableError
from apps.contracts.models import Contract
from apps.core.models import UserProfile
from apps.lesson_plans.models import LessonPlan
from apps.lessons.models import Session


def _pdf(*lines: str, form_value: str = "", invisible: str = "") -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    for i, line in enumerate(lines):
        c.drawString(60, 780 - 20 * i, line)
    if invisible:
        hidden = c.beginText(60, 400)
        hidden.setTextRenderMode(3)
        hidden.textLine(invisible)
        c.drawText(hidden)
    if form_value:
        c.acroForm.textfield(name="feld", value=form_value, x=60, y=500, width=300, height=20)
    c.save()
    return buffer.getvalue()


class PreviewTest(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()
        self.user = User.objects.create_user(username="tutor", password="pass")
        UserProfile.objects.create(user=self.user, subscription_tier="pro")
        self.contract = Contract.objects.create(
            user=self.user,
            first_name="Mia",
            last_name="Beispiel",
            hourly_rate=Decimal("20.00"),
            start_date=date.today(),
        )
        self.session = Session.objects.create(
            contract=self.contract, date=date.today(), start_time=time(14, 0), duration_minutes=60
        )
        self.client.login(username="tutor", password="pass")
        self.preview_url = reverse("ai:preview_lesson_plan", args=[self.session.pk])
        self.send_url = reverse("ai:generate_lesson_plan", args=[self.session.pk])
        patcher = patch("apps.ai.client.LLMClient.generate_text", return_value="Plan")
        self.model = patcher.start()
        self.addCleanup(patcher.stop)

    def _preview(self, **data):
        data.setdefault("confirm_no_personal_data", "1")
        return self.client.post(self.preview_url, data, HTTP_ACCEPT_LANGUAGE="de")

    def _confirmed(self, response, **changes):
        data = {
            "preview_token": response.context["preview_token"],
            "extra_notes": response.context["extra_notes"],
            "extra_pdf_text": response.context["extra_pdf_text"],
            "confirm_no_personal_data": "1",
        }
        data.update(changes)
        return data

    def _send(self, data):
        return self.client.post(self.send_url, data, HTTP_ACCEPT_LANGUAGE="de")

    def test_preview_sends_and_stores_nothing(self):
        r = self._preview(extra_notes="Mias Heft: Brüche üben, mia@example.com")
        self.assertContains(r, "Vor dem Absenden prüfen")
        self.assertContains(r, "<mark>[Schüler]</mark>")
        self.assertNotContains(r, "mia@example.com")
        self.assertIn("no-store", r["Cache-Control"])
        self.model.assert_not_called()
        self.assertEqual(LessonPlan.objects.count(), 0)
        self.assertNotIn("Brüche", str(dict(self.client.session)))

    def test_sent_text_is_exactly_the_shown_text(self):
        r = self._preview(
            extra_notes="Brüche üben\r\nName: Tom Muster\r\n" + "x" * 1990,
            extra_pdf=SimpleUploadedFile("a.pdf", _pdf("Aufgabe 1", "Mia rechnet")),
        )
        shown = r.context["prompt_html"]
        self.assertEqual(self._send(self._confirmed(r)).status_code, 302)
        sent = self.model.call_args.kwargs["prompt"]
        from apps.ai.preview import highlight_placeholders

        self.assertEqual(str(highlight_placeholders(sent)), str(shown))
        self.assertNotIn("Mia", sent)
        self.assertNotIn("Tom Muster", sent)

    def test_browser_line_endings_do_not_invalidate_the_preview(self):
        r = self._preview(extra_notes="Zeile eins\nZeile zwei")
        data = self._confirmed(r, extra_notes="Zeile eins\r\nZeile zwei")
        self.assertEqual(self._send(data).status_code, 302)
        self.model.assert_called_once()

    def test_changed_text_is_masked_again_and_not_sent(self):
        r = self._preview(extra_notes="Brüche")
        r2 = self._send(self._confirmed(r, extra_notes="Brüche mit Mia, Tel. 0151 2345678"))
        self.assertContains(r2, "wurde nichts gesendet")
        self.assertNotIn("2345678", r2.context["prompt_html"])
        self.model.assert_not_called()

    def test_changed_stored_data_invalidates_the_preview(self):
        r = self._preview(extra_notes="Brüche")
        Contract.objects.filter(pk=self.contract.pk).update(grade="7")
        self.assertContains(self._send(self._confirmed(r)), "wurde nichts gesendet")
        self.model.assert_not_called()

    def test_without_confirmation_nothing_is_sent(self):
        r = self._preview(extra_notes="Brüche")
        data = self._confirmed(r)
        del data["confirm_no_personal_data"]
        self.assertContains(self._send(data), "wurde nichts gesendet")
        self.model.assert_not_called()

    def test_direct_forged_and_foreign_requests_send_nothing(self):
        self._send({})
        self._send({"extra_notes": "x", "confirm_no_personal_data": "1"})
        self._send({"preview_token": "gefälscht", "confirm_no_personal_data": "1"})
        r = self._preview(extra_notes="Brüche")
        other = Session.objects.create(
            contract=self.contract, date=date.today(), start_time=time(16, 0), duration_minutes=60
        )
        self.client.post(reverse("ai:generate_lesson_plan", args=[other.pk]), self._confirmed(r))
        User.objects.create_user(username="fremd", password="pass")
        stranger = Client()
        stranger.login(username="fremd", password="pass")
        self.assertEqual(stranger.post(self.send_url, self._confirmed(r)).status_code, 404)
        self.assertEqual(stranger.post(self.preview_url, {}).status_code, 404)
        self.model.assert_not_called()

    def test_file_upload_directly_to_send_is_refused(self):
        r = self._preview()
        data = self._confirmed(r, extra_pdf=SimpleUploadedFile("a.pdf", _pdf("Mia")))
        self._send(data)
        self.model.assert_not_called()

    def test_expired_preview_sends_nothing(self):
        r = self._preview(extra_notes="Brüche")
        with patch("apps.ai.preview.TOKEN_MAX_AGE_SECONDS", -1):
            self._send(self._confirmed(r))
        self.model.assert_not_called()

    def test_a_preview_is_sent_only_once(self):
        r = self._preview(extra_notes="Brüche")
        data = self._confirmed(r)
        self._send(data)
        self._send(data)
        self.model.assert_called_once()

    def test_model_failure_keeps_the_text(self):
        self.model.side_effect = LLMServiceUnavailableError("x")
        r = self._preview(extra_notes="Brüche bleiben erhalten")
        r2 = self._send(self._confirmed(r))
        self.assertContains(r2, "Brüche bleiben erhalten")
        self.assertEqual(LessonPlan.objects.count(), 0)

    def test_first_submission_with_own_input_needs_confirmation(self):
        r = self.client.post(self.preview_url, {"extra_notes": "Brüche"})
        self.assertEqual(r.status_code, 302)

    def test_logged_out_user_gets_no_preview(self):
        self.client.logout()
        r = self.client.post(self.preview_url, {"extra_notes": "Brüche"})
        self.assertEqual(r.status_code, 302)
        self.model.assert_not_called()

    def test_markup_in_input_is_escaped(self):
        r = self._preview(extra_notes="</textarea><script>alert(1)</script>")
        self.assertNotContains(r, "<script>alert(1)</script>")

    def test_english_preview(self):
        r = self.client.post(self.preview_url, {}, HTTP_ACCEPT_LANGUAGE="en")
        self.assertContains(r, "Check before sending")

    def test_known_gaps_stay_visible_in_the_preview(self):
        text = "Mimi hat Dyskalkulie, Mutter Sandra Muster, Am Musterkamp 9a, Tel. 151 2345 6789"
        r = self._preview(extra_notes=text)
        for rest in ("Mimi", "Dyskalkulie", "Sandra Muster", "Musterkamp 9a", "151 2345 6789"):
            self.assertIn(rest, r.context["prompt_html"])

    def test_invisible_pdf_text_is_shown_in_the_preview(self):
        data = _pdf("Sichtbar", invisible="Unsichtbare Zeile")
        r = self._preview(extra_pdf=SimpleUploadedFile("a.pdf", data))
        self.assertIn("Unsichtbare Zeile", r.context["extra_pdf_text"])

    def test_pdf_form_field_values_are_neither_shown_nor_sent(self):
        data = _pdf("Sichtbar", form_value="Feldinhalt")
        r = self._preview(extra_pdf=SimpleUploadedFile("a.pdf", data))
        self.assertNotIn("Feldinhalt", r.context["prompt_html"])
        self._send(self._confirmed(r))
        self.assertNotIn("Feldinhalt", self.model.call_args.kwargs["prompt"])

    def test_get_returns_to_the_lesson_and_sends_nothing(self):
        target = reverse("lessons:detail", args=[self.session.pk])
        for url in (self.preview_url, self.send_url):
            self.assertRedirects(self.client.get(url), target, fetch_redirect_response=False)
        self.model.assert_not_called()
