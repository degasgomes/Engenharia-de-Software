from django.urls import path

from .views import WebhookView

urlpatterns = [path("github/webhook", WebhookView.as_view(), name="github-webhook")]
