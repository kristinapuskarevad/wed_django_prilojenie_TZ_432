"""
Представления сервиса MathCalc Web:

- главная страница с меню выбора задачи;
- решение квадратного уравнения (форма + результат + график);
- калькулятор формул (динамическая форма + шаги + визуализация);
- история вычислений с действиями «Открыть» и «Удалить».
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FormulaForm, QuadraticForm
from .models import Calculation
from .services.charts import parabola_chart, render_chart
from .services.formulas import (
    CATEGORIES,
    Formula,
    build_formula_summary,
    default_formula,
    formulas_by_category,
    get_formula,
)
from .services.quadratic import equation_text, fmt, solve_quadratic


def index(request):
    """Главная страница: меню выбора типа задачи."""
    return render(request, "tasks/index.html", {"categories": CATEGORIES})


def _load_record(request, task_type):
    """Загружает запись из истории (?load=<id>) для повторного расчёта."""
    load_id = request.GET.get("load")
    if not load_id or not load_id.isdigit():
        return None
    record = Calculation.objects.filter(pk=int(load_id), task_type=task_type).first()
    return record


def quadratic_view(request):
    """Квадратное уравнение: ввод a, b, c; вывод D, корней, вершины и графика."""
    form = QuadraticForm(request.POST or None)
    result = None
    loaded = None

    record = _load_record(request, Calculation.TYPE_QUADRATIC)
    if record is not None:
        # «Открыть» из истории: подставить данные и пересчитать.
        form = QuadraticForm(initial=record.inputs)
        solution = solve_quadratic(**record.inputs)
        result = _quadratic_payload(solution)
        loaded = record
    elif request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        inputs = {"a": data["a"], "b": data["b"], "c": data["c"]}
        solution = solve_quadratic(**inputs)
        record = Calculation.objects.create(
            task_type=Calculation.TYPE_QUADRATIC,
            inputs=inputs,
            summary=f"a = {fmt(data['a'])}, b = {fmt(data['b'])}, c = {fmt(data['c'])}",
        )
        result = _quadratic_payload(solution)
        loaded = record
        messages.success(request, "Решение сохранено в истории вычислений.")

    return render(
        request,
        "tasks/quadratic.html",
        {"form": form, "result": result, "loaded": loaded},
    )


def _quadratic_payload(solution) -> dict:
    """Готовит данные результата квадратного уравнения для шаблона."""
    return {
        "solution": solution,
        "equation_display": equation_text(solution.a, solution.b, solution.c),
        "d_display": fmt(solution.d),
        "vertex_display": f"({fmt(solution.vertex_x)}; {fmt(solution.vertex_y)})",
        "svg": parabola_chart(
            solution.a,
            solution.b,
            solution.c,
            solution.roots,
            solution.vertex_x,
            solution.vertex_y,
        ),
    }


def formula_view(request):
    """Калькулятор формул: категория -> формула -> динамические поля."""
    category = request.GET.get("category") or request.POST.get("category")
    if category not in CATEGORIES:
        category = "geometry"

    formula = get_formula(request.GET.get("formula") or request.POST.get("formula"))
    if formula is None or formula.category != category:
        formula = default_formula(category)

    form = FormulaForm(formula, request.POST or None)
    result = None
    loaded = None

    record = _load_record(request, Calculation.TYPE_FORMULA)
    if record is not None:
        # «Открыть» из истории: восстановить формулу, данные и пересчитать.
        saved_formula = get_formula(record.formula_id)
        if saved_formula is not None:
            formula = saved_formula
            category = formula.category
            initial = dict(record.inputs.get("values", {}))
            if formula.unit_mode:
                initial["unit"] = record.inputs.get(
                    _unit_key(formula), UNIT_DEFAULTS[formula.unit_mode]
                )
            form = FormulaForm(formula, initial=initial)
            result = _formula_payload(formula, initial)
            loaded = record
    elif request.method == "POST" and form.is_valid():
        values = form.variable_values()
        ctx = _unit_context(form, formula)
        computed = formula.compute(values, ctx)
        stored = {"values": {k: str(v) for k, v in values.items()}, **ctx}
        record = Calculation.objects.create(
            task_type=Calculation.TYPE_FORMULA,
            category=formula.category,
            formula_id=formula.id,
            inputs=stored,
            summary=build_formula_summary(formula, values, ctx),
        )
        result = {**computed, "svg": render_chart(computed["chart"])}
        loaded = record
        messages.success(request, "Расчёт сохранён в истории вычислений.")

    return render(
        request,
        "tasks/formula.html",
        {
            "form": form,
            "formula": formula,
            "category": category,
            "categories": CATEGORIES,
            "category_formulas": formulas_by_category(category),
            "result": result,
            "loaded": loaded,
        },
    )


UNIT_DEFAULTS = {"geometry": "cm", "motion": "si"}


def _unit_key(formula: Formula) -> str:
    """Ключ сохранённой единицы измерения (в JSON записи истории)."""
    return "unit" if formula.unit_mode == "geometry" else "unit_system"


def _unit_context(form, formula) -> dict:
    """Контекст единиц измерения для вычислений и сводки."""
    ctx = {}
    if formula.unit_mode == "geometry":
        ctx["unit"] = form.cleaned_data.get("unit", "cm")
    elif formula.unit_mode == "motion":
        ctx["unit_system"] = form.cleaned_data.get("unit", "si")
    return ctx


def _formula_payload(formula, initial) -> dict:
    """Пересчитывает формулу по сохранённым данным (для «Открыть»)."""
    values = {}
    for fld in formula.fields:
        raw = initial.get(fld.key)
        values[fld.key] = float(raw)
    ctx = {}
    if formula.unit_mode == "geometry":
        ctx["unit"] = initial.get("unit", "cm")
    elif formula.unit_mode == "motion":
        ctx["unit_system"] = initial.get("unit_system", "si")
    computed = formula.compute(values, ctx)
    return {**computed, "svg": render_chart(computed["chart"])}


def history_view(request):
    """Таблица истории вычислений."""
    records = Calculation.objects.all()
    return render(request, "tasks/history.html", {"records": records})


def history_delete(request, pk):
    """Удаляет запись из базы данных (кнопка «Удалить»)."""
    record = get_object_or_404(Calculation, pk=pk)
    if request.method == "POST":
        summary = record.summary
        record.delete()
        messages.success(request, f"Запись удалена: {summary}")
    return redirect("tasks:history")
