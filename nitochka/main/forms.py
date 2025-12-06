from django import forms

WIDTH_CHOICES = [
    ("50", "Пяльцы 10 см — 50 крестиков"),
    ("80", "Пяльцы 15 см — 80 крестиков"),
    ("110", "Пяльцы 20 см — 110 крестиков"),
    ("custom", "Своё значение (10-200)"),
]

COLORS_CHOICES = [
    ("10", "10 цветов — простая"),
    ("20", "20 цветов — средняя"),
    ("30", "30 цветов — детальная"),
    ("custom", "Своё значение (2-30)"),
]


class CrossStitchForm(forms.Form):
    image = forms.ImageField(label="Изображение")
    width_preset = forms.ChoiceField(
        choices=WIDTH_CHOICES,
        initial="80",
        label="Размер схемы",
    )
    width_custom = forms.IntegerField(
        required=False,
        min_value=10,
        max_value=200,
        label="Своя ширина",
    )
    colors_preset = forms.ChoiceField(
        choices=COLORS_CHOICES,
        initial="10",
        label="Количество цветов",
    )
    colors_custom = forms.IntegerField(
        required=False,
        min_value=2,
        max_value=30,
        label="Своё количество",
    )

    def clean(self):
        """Проверка, что при выборе 'custom' заполнены соответствующие поля."""
        cleaned_data = super().clean()

        if cleaned_data.get("width_preset") == "custom" and not cleaned_data.get(
            "width_custom"
        ):
            self.add_error("width_custom", "Укажите ширину (10-200)")

        if cleaned_data.get("colors_preset") == "custom" and not cleaned_data.get(
            "colors_custom"
        ):
            self.add_error("colors_custom", "Укажите количество (2-30)")

        return cleaned_data
