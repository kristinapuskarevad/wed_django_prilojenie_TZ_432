"""Регистрация модели истории вычислений в админ-панели."""

from django.contrib import admin

from .models import Calculation


@admin.register(Calculation)
class CalculationAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "task_type", "category", "formula_id", "summary")
    list_filter = ("task_type", "category")
    search_fields = ("summary", "formula_id")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
