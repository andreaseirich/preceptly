"""
Views for AI functions (lesson plan generation).

Sending always goes through a preview: the user sees the text, may change it
and confirms it. Only exactly the shown text is sent.
"""

import logging
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django_ratelimit.decorators import ratelimit
from redis.exceptions import RedisError

from apps.ai.pdf_extract import MAX_EXTRACTED_CHARS, PdfExtractionError, extract_pdf_text
from apps.ai.preview import (
    TOKEN_MAX_AGE_SECONDS,
    count_placeholders,
    highlight_placeholders,
    make_token,
    prompt_digest,
    read_token,
    readable_sections,
)
from apps.ai.services import LessonPlanGenerationError, LessonPlanService, PreviewOutdatedError
from apps.core.demo_guard import demo_ai_increment, demo_ai_limit_reached, is_demo_user
from apps.core.feature_flags import Feature, user_has_feature
from apps.lesson_plans.models import LessonPlan
from apps.lessons.models import Session

logger = logging.getLogger(__name__)

MAX_NOTES_CHARS = 2000
MAX_DAILY_GENERATIONS = 20


def _next_url(request, lesson_id):
    """The requested return address, if it points to this site, else the lesson page."""
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return next_url
    return reverse("lessons:detail", kwargs={"pk": lesson_id})


def _back(request, lesson_id, message):
    messages.error(request, message)
    return redirect(_next_url(request, lesson_id))


def post_or_back(view):
    """Reload, back button or language switch on a preview page: return to the lesson."""

    @wraps(view)
    def wrapper(request, lesson_id):
        if request.method != "POST":
            return redirect("lessons:detail", pk=lesson_id)
        return view(request, lesson_id)

    return wrapper


def fail_closed(view):
    """Without the shared cache neither limits nor single use can be checked: send nothing."""

    @wraps(view)
    def wrapper(request, lesson_id):
        try:
            return view(request, lesson_id)
        except RedisError as e:
            logger.error("Shared cache unavailable: %s", type(e).__name__)
            return _back(
                request,
                lesson_id,
                _(
                    "This function is temporarily unavailable. Nothing was sent to the language model."
                ),
            )

    return wrapper


def _posted_texts(request):
    return (
        (request.POST.get("extra_notes") or "").strip()[:MAX_NOTES_CHARS],
        (request.POST.get("extra_pdf_text") or "").strip()[:MAX_EXTRACTED_CHARS],
    )


def _render_preview(request, session, notes, pdf_text, notice=""):
    prepared = LessonPlanService().prepare_request(session, request.user, notes, pdf_text)
    digest = prompt_digest(prepared["system_prompt"], prepared["user_prompt"])
    response = render(
        request,
        "ai/preview.html",
        {
            "lesson": session,
            "notice": notice,
            "extra_notes": prepared["extra_notes"],
            "extra_pdf_text": prepared["extra_pdf_text"],
            "system_prompt": prepared["system_prompt"],
            "prompt_html": highlight_placeholders(prepared["user_prompt"]),
            "sections": readable_sections(prepared["user_prompt"]),
            "replaced_count": count_placeholders(prepared["user_prompt"]),
            "preview_token": make_token(digest, session.pk, request.user.id),
            "valid_minutes": TOKEN_MAX_AGE_SECONDS // 60,
            "max_notes": MAX_NOTES_CHARS,
            "max_pdf": MAX_EXTRACTED_CHARS,
            "next_url": _next_url(request, session.pk),
        },
    )
    response["Cache-Control"] = "no-store"
    return response


@login_required
@never_cache
@post_or_back
@fail_closed
@ratelimit(key="user", rate="60/h", method="POST", block=True)
def preview_lesson_plan(request, lesson_id):
    """Shows what would be sent. Sends nothing and counts against no generation limit."""
    session = get_object_or_404(Session, pk=lesson_id, contract__user=request.user)
    if not user_has_feature(request.user, Feature.FEATURE_AI_LESSON_PLANS):
        return _back(request, lesson_id, _("This function is only available for premium users."))

    notes, pdf_text = _posted_texts(request)
    pdf_file = request.FILES.get("extra_pdf")
    # A repeated check of already shown text carries a token; a first submission must confirm.
    first_pass = read_token(request.POST.get("preview_token"), session.pk, request.user.id) is None
    if (
        first_pass
        and (notes or pdf_text or pdf_file)
        and request.POST.get("confirm_no_personal_data") != "1"
    ):
        return _back(
            request,
            lesson_id,
            _(
                "Please confirm that your notes and material contain no confidential or personal information."
            ),
        )

    if pdf_file is not None:
        try:
            pdf_text = extract_pdf_text(pdf_file)
        except PdfExtractionError as e:
            return _back(request, lesson_id, str(e))

    return _render_preview(request, session, notes, pdf_text)


@login_required
@never_cache
@post_or_back
@fail_closed
@ratelimit(key="user", rate="20/h", method="POST", block=True)
def generate_lesson_plan(request, lesson_id):
    """
    Generates an AI lesson plan for a session - only for text that was shown in
    the preview and confirmed. Only available for premium users.
    """
    session = get_object_or_404(Session, pk=lesson_id, contract__user=request.user)
    if not user_has_feature(request.user, Feature.FEATURE_AI_LESSON_PLANS):
        return _back(request, lesson_id, _("This function is only available for premium users."))

    notes, pdf_text = _posted_texts(request)
    token = read_token(request.POST.get("preview_token"), session.pk, request.user.id)
    if token is None or request.FILES:
        if request.FILES or ((notes or pdf_text) and not request.POST.get("preview_token")):
            return _back(request, lesson_id, _("Please check the preview before sending."))
        return _render_preview(
            request, session, notes, pdf_text, _("Please check the preview before sending.")
        )

    service = LessonPlanService()
    prepared = service.prepare_request(session, request.user, notes, pdf_text)
    if token["d"] != prompt_digest(prepared["system_prompt"], prepared["user_prompt"]):
        return _render_preview(
            request,
            session,
            notes,
            pdf_text,
            _("The text has changed. Nothing was sent. Please check the new preview."),
        )
    if request.POST.get("confirm_no_personal_data") != "1":
        return _render_preview(
            request,
            session,
            notes,
            pdf_text,
            _("Nothing was sent. Please confirm that you have checked the text."),
        )

    # Demo-Konto: Tageslimit (3 KI-Generierungen)
    if is_demo_user(request.user) and demo_ai_limit_reached(request.user):
        return _back(
            request,
            lesson_id,
            _("Demo limit reached: max 3 AI generations per day per demo account."),
        )
    # Täglicher Quota-Cap (M8): Kosten-DoS verhindern
    daily_count = LessonPlan.objects.filter(
        contract__user=request.user,
        created_at__date=timezone.localdate(),
    ).count()
    if daily_count >= MAX_DAILY_GENERATIONS:
        return _back(request, lesson_id, _("Daily limit reached. Try again tomorrow."))

    # A confirmed preview can be sent once.
    if not cache.add(f"ai_preview_used:{token['n']}", 1, TOKEN_MAX_AGE_SECONDS):
        return _back(request, lesson_id, _("This preview has already been sent."))
    if is_demo_user(request.user):
        demo_ai_increment(request.user)

    try:
        lesson_plan = service.generate_lesson_plan(
            session,
            user=request.user,
            extra_notes=prepared["extra_notes"],
            extra_pdf_text=prepared["extra_pdf_text"],
            expected_digest=token["d"],
        )
    except PreviewOutdatedError:
        return _render_preview(
            request,
            session,
            notes,
            pdf_text,
            _("The text has changed. Nothing was sent. Please check the new preview."),
        )
    except LessonPlanGenerationError as e:
        # The exception message is always a string we set ourselves in
        # LessonPlanService (never raw provider/exception text), so it's
        # safe to show directly. The input is shown again so it is not lost.
        logger.error("Lesson plan generation failed: %s", type(e.__cause__).__name__)
        return _render_preview(request, session, notes, pdf_text, str(e))
    except Exception as e:
        logger.error("Unexpected error during lesson plan generation: %s", type(e).__name__)
        return _render_preview(
            request, session, notes, pdf_text, _("An error occurred. Please try again.")
        )

    messages.success(
        request,
        _("Lesson plan successfully generated! Model: {model}").format(
            model=lesson_plan.llm_model or "N/A"
        ),
    )
    return redirect(_next_url(request, lesson_id))
