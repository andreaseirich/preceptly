"""
URL-Konfiguration für Core-App (Dashboard, Einnahmen, Authentication).
"""

from django.urls import path

from apps.core import views
from apps.core.views import (
    AcceptAvvView,
    EuerPdfView,
    EuerView,
    ExpenseCreateView,
    ExpenseDeleteView,
    ExpenseListView,
    ExpenseUpdateView,
    TaxYearCsvView,
    TaxYearView,
)
from apps.core.views_account_email import (
    EmailChangeConfirmView,
    EmailRequiredView,
    EmailVerifyView,
    ResendVerificationView,
)
from apps.core.views_auth import RegisterView, TutorFlowLoginView, TutorFlowLogoutView
from apps.core.views_csp import csp_report
from apps.core.views_email_test import test_email
from apps.core.views_erecht24 import Erecht24PushView
from apps.core.views_erecht24_revocation import (
    Erecht24RevocationConfirmView,
    Erecht24RevocationWebhookView,
)
from apps.core.views_health import health_status
from apps.core.views_log_test import test_logs
from apps.core.views_password import (
    TutorPasswordResetCompleteView,
    TutorPasswordResetConfirmView,
    TutorPasswordResetDoneView,
    TutorPasswordResetView,
)
from apps.core.views_portal import TutorMessagesOverviewView, TutorMessageView
from apps.core.views_pwa import (
    manifest_view,
    push_subscribe_view,
    push_unsubscribe_view,
    service_worker_view,
)
from apps.core.views_reports import ReportsView
from apps.core.views_review_moderation import ReviewModerationView, moderate_review
from apps.core.views_seo import robots_txt
from apps.core.views_stats import DevStatsView
from apps.core.views_stripe import SubscriptionCheckoutView, SubscriptionPortalView

app_name = "core"

urlpatterns = [
    path("robots.txt", robots_txt, name="robots_txt"),
    path("erecht24/push/", Erecht24PushView.as_view(), name="erecht24_push"),
    path(
        "erecht24/revocation-webhook/",
        Erecht24RevocationWebhookView.as_view(),
        name="erecht24_revocation_webhook",
    ),
    path(
        "erecht24/revocation-confirm/<slug:token>/",
        Erecht24RevocationConfirmView.as_view(),
        name="erecht24_revocation_confirm",
    ),
    path("health/", health_status, name="health"),
    # Diagnose-Endpunkte: nur mit DEBUG=True erreichbar, in Produktion 404
    # (die Prüfung steht in den Views selbst).
    path("test-logs/", test_logs, name="test_logs"),
    path("test-email/", test_email, name="test_email"),
    path("login/", TutorFlowLoginView.as_view(), name="login"),
    path("logout/", TutorFlowLogoutView.as_view(), name="logout"),
    path("register/", RegisterView.as_view(), name="register"),
    path("password-reset/", TutorPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/sent/", TutorPasswordResetDoneView.as_view(), name="password_reset_done"),
    path(
        "password-reset/done/",
        TutorPasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
    path(
        "password-reset/<uidb64>/<token>/",
        TutorPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path("account/email/", EmailRequiredView.as_view(), name="email_required"),
    path("account/email/verify/<str:token>/", EmailVerifyView.as_view(), name="email_verify"),
    path(
        "account/email/verify-again/",
        ResendVerificationView.as_view(),
        name="email_verify_resend",
    ),
    path(
        "account/email/confirm/<str:token>/",
        EmailChangeConfirmView.as_view(),
        name="email_change_confirm",
    ),
    path("", views.LandingPageView.as_view(), name="landing"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("income/", views.IncomeOverviewView.as_view(), name="income"),
    path("reports/", ReportsView.as_view(), name="reports"),
    path("settings/", views.SettingsView.as_view(), name="settings"),
    path("reviews/moderate/", ReviewModerationView.as_view(), name="review_moderation"),
    path("reviews/moderate/<int:pk>/", moderate_review, name="moderate_review"),
    path(
        "settings/subscription/checkout/",
        SubscriptionCheckoutView.as_view(),
        name="subscription_checkout",
    ),
    path(
        "settings/subscription/portal/",
        SubscriptionPortalView.as_view(),
        name="subscription_portal",
    ),
    # Legal pages
    path("legal/imprint/", views.LegalImprintView.as_view(), name="legal_imprint"),
    path("legal/privacy/", views.LegalPrivacyView.as_view(), name="legal_privacy"),
    path("legal/terms/", views.LegalTermsView.as_view(), name="legal_terms"),
    path("legal/about/", views.LegalAboutView.as_view(), name="legal_about"),
    path("legal/withdrawal/", views.LegalWithdrawalView.as_view(), name="legal_withdrawal"),
    path("legal/avv/", views.LegalAvvView.as_view(), name="legal_avv"),
    path("legal/accept-avv/", AcceptAvvView.as_view(), name="accept_avv"),
    # PWA routes
    path("manifest.json", manifest_view, name="manifest"),
    path("sw.js", service_worker_view, name="service_worker"),
    path("push/subscribe/", push_subscribe_view, name="push_subscribe"),
    path("push/unsubscribe/", push_unsubscribe_view, name="push_unsubscribe"),
    path("tax-year/", TaxYearView.as_view(), name="tax_year"),
    path("tax-year/csv/", TaxYearCsvView.as_view(), name="tax_year_csv"),
    path("expenses/", ExpenseListView.as_view(), name="expense_list"),
    path("expenses/new/", ExpenseCreateView.as_view(), name="expense_create"),
    path("expenses/<int:pk>/edit/", ExpenseUpdateView.as_view(), name="expense_update"),
    path("expenses/<int:pk>/delete/", ExpenseDeleteView.as_view(), name="expense_delete"),
    path("tax-year/euer/", EuerView.as_view(), name="euer"),
    path("tax-year/euer/pdf/", EuerPdfView.as_view(), name="euer_pdf"),
    path("messages/", TutorMessagesOverviewView.as_view(), name="tutor_messages_overview"),
    path("students/<int:pk>/messages/", TutorMessageView.as_view(), name="tutor_messages"),
    path("api/detect-timezone/", views.AutoDetectTimezoneView.as_view(), name="detect_timezone"),
    path("dev/stats/", DevStatsView.as_view(), name="dev_stats"),
    path("csp-report/", csp_report, name="csp_report"),
    path("faq/", views.FaqView.as_view(), name="faq"),
    path("ai-data/", views.AiDataView.as_view(), name="ai_data"),
    path("review/submit/", views.SubmitReviewView.as_view(), name="submit_review"),
]
