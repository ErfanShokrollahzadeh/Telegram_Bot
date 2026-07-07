from django.urls import path

from bot import views

urlpatterns = [
    # Telegram sends updates here.
    # The token in the URL acts as a shared secret for authentication.
    path("webhook/<str:bot_token>/", views.webhook_view, name="webhook"),
]
