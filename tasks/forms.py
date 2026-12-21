"""
Формы ввода с валидацией:

- QuadraticForm — коэффициенты a, b, c (проверка a != 0);
- FormulaForm   — динамическая форма под выбранную формулу
  (числовые поля под переменные + выбор единиц измерения).

Проверки: пустые поля, буквы вместо чисел (FloatField), математические
ограничения — в FormulaForm.clean() через формульные валидаторы.
"""

from django import forms

from .services.formulas import (
    UNIT_CHOICES,
    Formula,
    FormulaError,
)
from .models import Calculation

NUMBER_WIDGET = forms.TextInput(
    attrs={"inputmode": "decimal", "placeholder": "число", "class": "input"}
)

NUMBER_ERRORS = {
    "invalid": "Введите корректное число (можно с точкой)",
    "required": "Заполните поле",
    "max_value": "Слишком большое значение",
    "min_value": "Слишком малое значение",
}


class QuadraticForm(forms.Form):
    """Форма коэффициентов квадратного уравнения."""

    a = forms.FloatField(label="Коэффициент a", widget=NUMBER_WIDGET, error_messages=NUMBER_ERRORS)
    b = forms.FloatField(label="Коэффициент b", widget=NUMBER_WIDGET, error_messages=NUMBER_ERRORS)
    c = forms.FloatField(label="Коэффициент c", widget=NUMBER_WIDGET, error_messages=NUMBER_ERRORS)

    def clean_a(self):
        a = self.cleaned_data["a"]
        if a == 0:
            raise forms.ValidationError(
                "Коэффициент a не может быть равен 0: уравнение не будет квадратным"
            )
        return a


class FormulaForm(forms.Form):
    """Динамическая форма калькулятора формул (поля зависят от формулы)."""

    def __init__(self, formula: Formula, data=None, initial=None, **kwargs):
        super().__init__(data=data, initial=initial, **kwargs)
        self.formula = formula
        for fld in formula.fields:
            self.fields[fld.key] = forms.FloatField(
                label=fld.label, widget=NUMBER_WIDGET, error_messages=NUMBER_ERRORS
            )
        if formula.unit_mode:
            self.fields["unit"] = forms.ChoiceField(
                label="Единицы измерения",
                choices=UNIT_CHOICES[formula.unit_mode],
                widget=forms.Select(attrs={"class": "select"}),
            )

    def unit_value(self) -> str:
        """Выбранная единица измерения (для контекста вычислений)."""
        if not self.formula.unit_mode:
            return ""
        value = self.cleaned_data.get("unit")
        return value or UNIT_CHOICES[self.formula.unit_mode][0][0]

    def variable_values(self) -> dict:
        """Значения переменных формулы."""
        return {
            fld.key: self.cleaned_data[fld.key] for fld in self.formula.fields
        }

    def clean(self):
        cleaned = super().clean()
        if any(fld.key in self.errors for fld in self.formula.fields):
            return cleaned
        values = self.variable_values()
        try:
            self.formula.validate(values)
        except FormulaError as exc:
            if exc.field:
                self.add_error(exc.field, str(exc))
            else:
                raise forms.ValidationError(str(exc))
        return cleaned
