"""
The readable view must show everything that is sent. All data here is invented.
"""

import html
import re
from datetime import date, time, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import translation
from redis.exceptions import ConnectionError as RedisConnectionError

from apps.ai.preview import FIXED_LINES, readable_sections
from apps.ai.services import LessonPlanService
from apps.contracts.models import Contract
from apps.core.models import UserProfile
from apps.lesson_plans.models import LessonPlan
from apps.lessons.models import Session

UNREACHABLE = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:1/0",
    }
}


def _flat(sections) -> str:
    texts = []
    for section in sections:
        texts.append(str(section["title"]))
        for row in section["rows"]:
            texts += [str(row["label"]), str(row["value"])]
    return html.unescape(re.sub(r"</?mark[^>]*>", "", " ".join(texts)))


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()
        self.user = User.objects.create_user(username="tutor", password="pass")
        UserProfile.objects.create(user=self.user, subscription_tier="pro")
        self.contract = Contract.objects.create(
            user=self.user,
            first_name="Mia",
            last_name="Beispiel",
            grade="6",
            subjects="Mathe",
            notes="Apfelkern-816",
            hourly_rate=Decimal("20.00"),
            start_date=date.today(),
        )
        self.session = Session.objects.create(
            contract=self.contract,
            date=date.today() + timedelta(days=1),
            start_time=time(14, 0),
            duration_minutes=60,
            notes="Zitronenbaum-815",
        )
        self.client.login(username="tutor", password="pass")
        self.preview_url = reverse("ai:preview_lesson_plan", args=[self.session.pk])
        self.send_url = reverse("ai:generate_lesson_plan", args=[self.session.pk])
        patcher = patch("apps.ai.client.LLMClient.generate_text", return_value="Plan")
        self.model = patcher.start()
        self.addCleanup(patcher.stop)

    def preview(self, **data):
        data.setdefault("confirm_no_personal_data", "1")
        return self.client.post(self.preview_url, data)


class ReadableViewTest(Base):
    notes = "Mia übt Brüche.\n- Punkt eins\n**Fett:** bleibt\nRuf 0151 2345678 an"
    pdf = "# Arbeitsblatt\nAufgabe 1: 1/2 + 1/4\nDr. Unbekannt aus Musterhausen"

    def prepared(self):
        return LessonPlanService().prepare_request(self.session, self.user, self.notes, self.pdf)

    def test_every_line_of_the_sent_text_is_visible(self):
        prompt = self.prepared()["user_prompt"]
        with translation.override("de"):
            shown = _flat(readable_sections(prompt))
        replaced = {
            "[REDACTED]": "[Entfernt]",
            "[FILTERED]": "[Entfernt]",
            "[Schüler]": "[Ersetzt: Schüler]",
            "[Person]": "[Ersetzt: Person]",
        }
        inside = False
        for line in prompt.split("\n"):
            rest = line
            if "<user_provided_untrusted>" in line:
                rest, inside = line.split("<user_provided_untrusted>")[0], True
            elif line.strip() == "</user_provided_untrusted>":
                inside = False
                continue
            elif not inside:
                if line.strip() in FIXED_LINES:
                    continue
            if not inside or rest != line:
                rest = re.sub(r"^\*\*(.+?):\*\*", "", rest.strip())
                rest = re.sub(r"^- (Name|Klasse|Fach|Dauer|Notizen):", "", rest)
                rest = rest.replace(" Minuten", "")
            for key, value in replaced.items():
                rest = rest.replace(key, value)
            self.assertIn(rest.strip(), shown, line)

    def test_user_text_stays_unchanged_and_markup_of_the_template_disappears(self):
        shown = _flat(readable_sections(self.prepared()["user_prompt"]))
        self.assertIn("**Fett:** bleibt", shown)
        self.assertIn("# Arbeitsblatt", shown)
        self.assertNotIn("user_provided_untrusted", shown)
        self.assertNotIn("**Unterrichtsstunde", shown)

    def test_unknown_lines_are_shown(self):
        shown = _flat(readable_sections("**Neu:**\nunbekannte Zeile 4711\n- Telefon: 4712"))
        self.assertIn("unbekannte Zeile 4711", shown)
        self.assertIn("4712", shown)

    def test_page_has_both_views_and_translated_marks(self):
        response = self.client.post(
            self.preview_url,
            {"extra_notes": "Mia <script>alert(1)</script>", "confirm_no_personal_data": "1"},
            HTTP_ACCEPT_LANGUAGE="de",
        )
        page = response.content.decode()
        self.assertIn("Technische Modellanfrage anzeigen", page)
        self.assertIn("&lt;user_provided_untrusted&gt;", page)
        self.assertIn('<mark class="ai-mark">[Entfernt]</mark>', page)
        self.assertIn("[Ersetzt: Schüler]", page)
        self.assertNotIn("<script>alert(1)", page)
        self.assertNotIn("Zitronenbaum-815", page.split("<form")[-1])
        self.assertNotIn("Apfelkern-816", page.split("data-ai-preview")[-1])
        self.assertIn("no-store", response["Cache-Control"])

    def test_system_instruction_contains_no_user_data(self):
        first = self.prepared()["system_prompt"]
        self.contract.first_name, self.contract.grade = "Anders", "12"
        self.session.notes = "ganz anders"
        second = LessonPlanService().prepare_request(self.session, self.user, "x", "y")
        self.assertEqual(first, second["system_prompt"])

    def test_nothing_of_the_preview_is_logged_or_stored(self):
        with self.assertLogs(level="DEBUG") as logs:
            import logging

            logging.getLogger("apps.ai").debug("marker")
            self.preview(extra_notes="Geheimwort Zitronenfalter")
        self.assertNotIn("Zitronenfalter", "\n".join(logs.output))
        self.assertNotIn("Zitronenfalter", str(dict(self.client.session.items())))
        self.assertEqual(LessonPlan.objects.count(), 0)
        self.model.assert_not_called()


class CacheOutageTest(Base):
    def test_unreachable_cache_sends_nothing(self):
        token = self.preview().context["preview_token"]
        with override_settings(CACHES=UNREACHABLE):
            for url in (self.send_url, self.preview_url):
                response = self.client.post(
                    url, {"preview_token": token, "confirm_no_personal_data": "1"}
                )
                self.assertEqual(response.status_code, 302)
        self.model.assert_not_called()
        self.assertEqual(LessonPlan.objects.count(), 0)

    def test_cache_failing_only_at_single_use_sends_nothing(self):
        token = self.preview().context["preview_token"]
        with patch("apps.ai.views.cache.add", side_effect=RedisConnectionError()):
            response = self.client.post(
                self.send_url, {"preview_token": token, "confirm_no_personal_data": "1"}
            )
        self.assertEqual(response.status_code, 302)
        self.model.assert_not_called()
