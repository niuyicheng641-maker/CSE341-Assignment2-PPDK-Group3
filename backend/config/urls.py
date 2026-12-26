"""Root URL configuration: everything is under /api/."""
from django.urls import include, path

urlpatterns = [
    path("api/", include("routes_controller.learning")),
    path("api/", include("routes_controller.urls")),
]
