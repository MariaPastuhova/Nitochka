from django.urls import path
from . import views


urlpatterns = [
    path('index', views.index, name='index'),
    path('api/advice/', views.api_get_advice, name='api_advice'),
]