from django.urls import path

from . import views

urlpatterns = [
    path("", views.first, name="first"),
    path("scheme", views.scheme, name="scheme"),
    path("profile", views.profile, name="profile"),
]
