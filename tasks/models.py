"""
Модель истории вычислений.

Каждый успешный расчёт сохраняется в базу данных: тип задачи, исходные
данные (в формате JSON) и краткая сводка для таблицы истории. Запись
позволяет повторно открыть расчёт (данные подставляются обратно в форму
и результат отрисовывается заново) или удалить её.
"""

from django.db import models


class Calculation(models.Model):
    """Один сохранённый расчёт (квадратное уравнение или формула)."""

    TYPE_QUADRATIC = "quadratic"
    TYPE_FORMULA = "formula"
    TYPE_CHOICES = [
        (TYPE_QUADRATIC, "Квадратное уравнение"),
        (TYPE_FORMULA, "Калькулятор формул"),
    ]

    CATEGORY_CHOICES = [
        ("geometry", "Геометрия"),
        ("physics", "Физика"),
        ("finance", "Финансы"),
    ]

    task_type = models.CharField("Тип задачи", max_length=20, choices=TYPE_CHOICES)
    category = models.CharField(
        "Категория формулы", max_length=20, blank=True, choices=CATEGORY_CHOICES
    )
    formula_id = models.CharField("Идентификатор формулы", max_length=50, blank=True)
    inputs = models.JSONField("Входные данные", default=dict)
    summary = models.CharField("Сводка входных данных", max_length=255)
    created_at = models.DateTimeField("Дата и время расчёта", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "вычисление"
        verbose_name_plural = "история вычислений"

    def __str__(self):
        return f"[{self.get_task_type_display()}] {self.summary} ({self.created_at:%d.%m.%Y %H:%M})"
