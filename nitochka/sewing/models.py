from django.db import models
from django.contrib.auth.models import User


class Advice(models.Model):
    """Модель для хранения советов по рукоделию"""

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    # Что ввел пользователь
    user_query = models.TextField(verbose_name="Запрос пользователя")

    # Флаг "не по теме"
    off_topic = models.BooleanField(default=False, verbose_name="Не по теме")

    # Что ответила нейросеть
    topic = models.CharField(max_length=100, verbose_name="Тема", blank=True)
    advice_type = models.CharField(max_length=100, verbose_name="Тип совета", blank=True)
    recommendations = models.TextField(verbose_name="Рекомендации", blank=True)
    materials = models.TextField(verbose_name="Материалы", blank=True)
    techniques = models.TextField(verbose_name="Техники", blank=True)
    tips = models.TextField(verbose_name="Советы", blank=True)
    warnings = models.TextField(verbose_name="Предупреждения", blank=True)

    # Полный ответ нейросети
    raw_response = models.JSONField(verbose_name="Полный ответ", default=dict, blank=True)

    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Совет"
        verbose_name_plural = "Советы"
        ordering = ['-created_at']

    def __str__(self):
        return f"{'[НЕ ПО ТЕМЕ] ' if self.off_topic else ''}{self.topic or 'Совет'} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"