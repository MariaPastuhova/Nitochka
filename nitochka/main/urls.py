from django.urls import path

from . import views

urlpatterns = [
    path("", views.first, name="first"),
    path("scheme", views.scheme, name="scheme"),
    path("patterns", views.patterns, name="patterns"),
    path("profile", views.profile, name="profile"),
]
