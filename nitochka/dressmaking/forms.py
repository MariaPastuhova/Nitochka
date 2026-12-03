from django import forms
from .models import MeasurementSet


class MeasurementForm(forms.ModelForm):
    """Форма для ввода мерок"""

    class Meta:
        model = MeasurementSet
        exclude = ['user', 'created_at', 'updated_at', 'half_chest', 'half_waist', 'half_hips', 'half_neck']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название набора мерок'}),
            'height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'chest': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'waist': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'hips': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'neck': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'back_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'front_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'hip_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'armhole_height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'shoulder_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'sleeve_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'garment_length': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'arm_circumference': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'chest_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'armhole_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'hips_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'neck_back_width_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'neck_back_height_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'back_mid_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'waist_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
            'arm_ease': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'}),
        }
        labels = {
            'name': 'Название набора мерок',
            'height': 'Рост (см)',
            'chest': 'Обхват груди (см)',
            'waist': 'Обхват талии (см)',
            'hips': 'Обхват бёдер (см)',
            'neck': 'Обхват шеи (см)',
            'back_length': 'Длина спины до талии (Дтс, см)',
            'front_length': 'Длина переда до талии (Дтп, см)',
            'hip_length': 'Длина до линии бёдер (Длб, см)',
            'armhole_height': 'Высота проймы задняя (Впрз, см)',
            'shoulder_length': 'Длина плеча (Шп, см)',
            'sleeve_length': 'Длина рукава (Др, см)',
            'garment_length': 'Длина изделия (см)',
            'arm_circumference': 'Обхват плеча (Оп, см)',
            'chest_ease': 'Прибавка по груди (Пг, см)',
            'armhole_ease': 'Прибавка на свободу проймы (Пспр, см)',
            'hips_ease': 'Прибавка по бёдрам (Пб, см)',
            'neck_back_width_ease': 'Прибавка к ширине горловины спинки (Пшгс, см)',
            'neck_back_height_ease': 'Прибавка к высоте горловины спинки (Пвгс, см)',
            'back_mid_ease': 'Прибавка к длине средней линии спинки (Пдтс, см)',
            'waist_ease': 'Прибавка по талии (Пт, см)',
            'arm_ease': 'Прибавка к обхвату плеча (Поп, см)',
        }


class PatternSelectForm(forms.Form):
    """Выбор типа выкройки"""
    pattern_type = forms.ChoiceField(
        choices=[('skirt', 'Прямая юбка'), ('tshirt', 'Футболка')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )