from django.urls import path

from .views import webhook

app_name = "shiplico"
urlpatterns = [path("webhook", webhook, name="webhook")]
