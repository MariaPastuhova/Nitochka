from django.urls import path
from . import views

app_name = 'dressmaking'

urlpatterns = [
    path('measurements/', views.measurements_list, name='measurements_list'),
    path('measurements/create/', views.create_measurements, name='create_measurements'),
    path('measurements/<int:measurement_id>/select/', views.select_pattern, name='select_pattern'),
    path('patterns/', views.pattern_list, name='pattern_list'),
    path('patterns/<int:pattern_id>/', views.pattern_detail, name='pattern_detail'),
    path('patterns/<int:pattern_id>/export/<str:format>/', views.export_pattern, name='export_pattern'),
    path('generate/<int:measurement_id>/<str:pattern_type>/', views.generate_pattern, name='generate_pattern'),
]