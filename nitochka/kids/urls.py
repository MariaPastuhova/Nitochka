from django.urls import path

from . import views

urlpatterns = [
    path("first_kids", views.first_kids, name="first_kids"),
    path("draw", views.draw, name="draw"),
    path("bear", views.bear, name="bear"),
    path("bunny", views.bunny, name="bunny"),
    path("car", views.car, name="car"),
    path("flower", views.flower, name="flower"),
]
