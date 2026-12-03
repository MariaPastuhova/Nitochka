from django.db import models
from django.contrib.auth.models import User


class MeasurementSet(models.Model):
    """Набор мерок пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='measurements', null=True, blank=True)
    name = models.CharField(max_length=100, default='', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Основные мерки для построения футболки
    height = models.FloatField(verbose_name='Рост (см)', default=170)
    chest = models.FloatField(verbose_name='Обхват груди (см)', default=85)  # ОГ - полный обхват
    half_chest = models.FloatField(verbose_name='Полуобхват груди (см)', default=42.5)  # Сг3
    waist = models.FloatField(verbose_name='Обхват талии (см)', default=70)
    half_waist = models.FloatField(verbose_name='Полуобхват талии (см)', default=35)
    hips = models.FloatField(verbose_name='Обхват бёдер (см)', default=96)
    half_hips = models.FloatField(verbose_name='Полуобхват бёдер (см)', default=48)
    neck = models.FloatField(verbose_name='Обхват шеи (см)', default=34)
    half_neck = models.FloatField(verbose_name='Полуобхват шеи (см)', default=17)

    # Длины
    back_length = models.FloatField(verbose_name='Длина спины до талии (см)', default=40)  # Дтс
    front_length = models.FloatField(verbose_name='Длина переда до талии (см)', default=41)  # Дтп
    hip_length = models.FloatField(verbose_name='Длина до линии бёдер (см)', default=19.5)  # Длб
    armhole_height = models.FloatField(verbose_name='Высота проймы задняя (см)', default=19)  # Впрз
    shoulder_length = models.FloatField(verbose_name='Длина плеча (см)', default=13)  # Шп
    sleeve_length = models.FloatField(verbose_name='Длина рукава (см)', default=26)  # Др
    garment_length = models.FloatField(verbose_name='Длина изделия (см)', default=65)

    # Обхваты для рукава
    arm_circumference = models.FloatField(verbose_name='Обхват плеча (см)', default=28)  # Оп

    # Прибавки
    chest_ease = models.FloatField(verbose_name='Прибавка по груди (Пг)', default=5)
    armhole_ease = models.FloatField(verbose_name='Прибавка на свободу проймы (Пспр)', default=3.5)
    hips_ease = models.FloatField(verbose_name='Прибавка по бёдрам (Пб)', default=3)
    neck_back_width_ease = models.FloatField(verbose_name='Прибавка к ширине горловины спинки (Пшгс)', default=1)
    neck_back_height_ease = models.FloatField(verbose_name='Прибавка к высоте горловины спинки (Пвгс)', default=0.2)
    back_mid_ease = models.FloatField(verbose_name='Прибавка к длине средней линии спинки (Пдтс)', default=0.5)
    waist_ease = models.FloatField(verbose_name='Прибавка по талии (Пт)', default=3)
    arm_ease = models.FloatField(verbose_name='Прибавка к обхвату плеча (Поп)', default=6)

    def save(self, *args, **kwargs):
        """Автоматически рассчитываем полуобхваты из полных обхватов"""
        self.half_chest = self.chest / 2
        self.half_waist = self.waist / 2
        self.half_hips = self.hips / 2
        self.half_neck = self.neck / 2
        super().save(*args, **kwargs)

    def get_measurements_dict(self):
        """Возвращает словарь мерок для формул"""
        return {
            # Основные мерки
            'Рост': self.height,
            'ОГ': self.chest,
            'Сг3': self.half_chest,
            'ОТ': self.waist,
            'Ст': self.half_waist,
            'ОБ': self.hips,
            'Сб': self.half_hips,
            'Сш': self.half_neck,

            # Длины
            'Дтс': self.back_length,
            'Дтп': self.front_length,
            'Длб': self.hip_length,
            'Впрз': self.armhole_height,
            'Шп': self.shoulder_length,
            'Др': self.sleeve_length,
            'Ди': self.garment_length,

            # Обхваты
            'Оп': self.arm_circumference,

            # Прибавки
            'Пг': self.chest_ease,
            'Пспр': self.armhole_ease,
            'Пб': self.hips_ease,
            'Пшгс': self.neck_back_width_ease,
            'Пвгс': self.neck_back_height_ease,
            'Пдтс': self.back_mid_ease,
            'Пт': self.waist_ease,
            'Поп': self.arm_ease,
        }

    def __str__(self):
        return self.name if self.name else f"Мерки от {self.created_at.strftime('%d.%m.%Y')}"


class Pattern(models.Model):
    """Сохранённая выкройка"""
    PATTERN_TYPES = [
        ('skirt', 'Прямая юбка'),
        ('tshirt', 'Футболка'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='patterns', null=True, blank=True)
    measurement_set = models.ForeignKey(MeasurementSet, on_delete=models.CASCADE)
    pattern_type = models.CharField(max_length=10, choices=PATTERN_TYPES)
    name = models.CharField(max_length=200)
    svg_data = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name