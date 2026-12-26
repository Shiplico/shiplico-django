from django.urls import include, path

urlpatterns = [path("shiplico/", include("shiplico_django.urls"))]
