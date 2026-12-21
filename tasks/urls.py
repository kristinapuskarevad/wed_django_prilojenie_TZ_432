"""Маршруты приложения «tasks»."""

from django.urls import path

from . import views

app_name = "tasks"

urlpatterns = [
    path("", views.index, name="index"),
    path("quadratic/", views.quadratic_view, name="quadratic"),
    path("formula/", views.formula_view, name="formula"),
    path("history/", views.history_view, name="history"),
    path("history/<int:pk>/delete/", views.history_delete, name="history-delete"),
]
