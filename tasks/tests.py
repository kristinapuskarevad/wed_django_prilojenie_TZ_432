"""
Тесты MathCalc Web: сервисы вычислений, валидация и представления.
Запуск: python manage.py test tasks
"""

import math

from django.test import TestCase, Client

from .models import Calculation
from .services.formulas import (
    FormulaError,
    build_formula_summary,
    get_formula,
)
from .services.quadratic import solve_quadratic
from .services.charts import parabola_chart, render_chart


class QuadraticServiceTests(TestCase):
    """Вычисление квадратного уравнения."""

    def test_two_roots(self):
        result = solve_quadratic(1, -3, 2)
        self.assertEqual(result.d, 1)
        self.assertEqual(len(result.roots), 2)
        self.assertAlmostEqual(result.roots[0], 1.0)
        self.assertAlmostEqual(result.roots[1], 2.0)

    def test_one_root(self):
        result = solve_quadratic(1, -2, 1)
        self.assertEqual(result.d, 0)
        self.assertEqual(len(result.roots), 1)
        self.assertAlmostEqual(result.roots[0], 1.0)

    def test_no_real_roots(self):
        result = solve_quadratic(1, 0, 1)
        self.assertEqual(result.d, -4)
        self.assertEqual(result.roots, [])
        self.assertIn("нет", result.headline.lower())

    def test_vertex(self):
        result = solve_quadratic(1, -3, 2)
        self.assertAlmostEqual(result.vertex_x, 1.5)
        self.assertAlmostEqual(result.vertex_y, -0.25)

    def test_negative_leading_coefficient(self):
        result = solve_quadratic(-1, 0, 4)
        self.assertEqual(len(result.roots), 2)
        for root in result.roots:
            self.assertAlmostEqual(abs(root), 2.0)

    def test_steps_present(self):
        result = solve_quadratic(1, -3, 2)
        self.assertGreaterEqual(len(result.steps), 5)
        self.assertIn("D = b² - 4ac", result.steps[1])


class FormulaServiceTests(TestCase):
    """Вычисления по формулам реестра."""

    def test_circle_area(self):
        formula = get_formula("circle_area")
        data = formula.compute({"r": 5}, {"unit": "cm"})
        self.assertAlmostEqual(data["value"], math.pi * 25)
        self.assertIn("78.54 см²", data["results"][0])

    def test_circle_area_units_meters(self):
        formula = get_formula("circle_area")
        data = formula.compute({"r": 5}, {"unit": "m"})
        self.assertIn("м²", data["results"][0])

    def test_triangle_area_heron(self):
        formula = get_formula("triangle_area")
        data = formula.compute({"a": 3, "b": 4, "c": 5}, {"unit": "cm"})
        self.assertAlmostEqual(data["value"], 6.0)

    def test_triangle_inequality(self):
        formula = get_formula("triangle_area")
        with self.assertRaises(FormulaError):
            formula.validate({"a": 1, "b": 2, "c": 10})

    def test_ohm_division_by_zero(self):
        formula = get_formula("ohm_i")
        with self.assertRaises(FormulaError) as ctx:
            formula.validate({"U": 10, "R": 0})
        self.assertIn("ноль", str(ctx.exception))

    def test_compound_interest(self):
        formula = get_formula("compound_interest")
        data = formula.compute({"P": 10000, "r": 5, "t": 3}, {})
        self.assertAlmostEqual(data["value"], 10000 * 1.05 ** 3)

    def test_discount_validation(self):
        formula = get_formula("discount")
        with self.assertRaises(FormulaError):
            formula.validate({"P": 100, "d": 150})

    def test_summary(self):
        formula = get_formula("circle_area")
        summary = build_formula_summary(formula, {"r": 5}, {"unit": "cm"})
        self.assertIn("Площадь круга", summary)
        self.assertIn("5 см", summary)

    def test_registry_complete(self):
        categories = {}
        from .services.formulas import FORMULAS
        for formula in FORMULAS:
            categories.setdefault(formula.category, 0)
            categories[formula.category] += 1
        self.assertEqual(categories, {"geometry": 6, "physics": 6, "finance": 4})
        self.assertEqual(len(FORMULAS), 16)


class ChartTests(TestCase):
    """Генерация SVG-визуализаций."""

    def test_parabola_svg(self):
        result = solve_quadratic(1, -3, 2)
        svg = parabola_chart(1, -3, 2, result.roots, result.vertex_x, result.vertex_y)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("</svg>", svg)
        self.assertEqual(svg.count("circle"), 3)  # 2 корня + вершина

    def test_line_chart(self):
        formula = get_formula("compound_interest")
        data = formula.compute({"P": 10000, "r": 5, "t": 3}, {})
        svg = render_chart(data["chart"])
        self.assertIn("<path", svg)

    def test_triangle_figure(self):
        formula = get_formula("triangle_area")
        data = formula.compute({"a": 3, "b": 4, "c": 5}, {"unit": "cm"})
        svg = render_chart(data["chart"])
        self.assertIn("<polygon", svg)


class QuadraticViewTests(TestCase):
    """Представление квадратного уравнения и история."""

    def setUp(self):
        self.client = Client()

    def test_page_renders(self):
        response = self.client.get("/quadratic/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Квадратное уравнение")

    def test_post_creates_history(self):
        response = self.client.post("/quadratic/", {"a": "1", "b": "-3", "c": "2"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Корни")
        self.assertEqual(Calculation.objects.count(), 1)
        record = Calculation.objects.first()
        self.assertEqual(record.task_type, "quadratic")
        self.assertIn("a = 1", record.summary)

    def test_a_zero_rejected(self):
        response = self.client.post("/quadratic/", {"a": "0", "b": "2", "c": "1"})
        self.assertEqual(Calculation.objects.count(), 0)
        self.assertContains(response, "не может быть равен 0")

    def test_letters_rejected(self):
        response = self.client.post("/quadratic/", {"a": "abc", "b": "2", "c": "1"})
        self.assertEqual(Calculation.objects.count(), 0)
        self.assertContains(response, "Введите корректное число")

    def test_empty_fields_rejected(self):
        response = self.client.post("/quadratic/", {"a": "", "b": "", "c": ""})
        self.assertEqual(Calculation.objects.count(), 0)
        self.assertContains(response, "Заполните поле")

    def test_open_from_history(self):
        record = Calculation.objects.create(
            task_type="quadratic",
            inputs={"a": 1.0, "b": -3.0, "c": 2.0},
            summary="a = 1, b = -3, c = 2",
        )
        response = self.client.get(f"/quadratic/?load={record.pk}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Корни: x₁ = 1, x₂ = 2")
        self.assertContains(response, "загружены из истории")


class FormulaViewTests(TestCase):
    """Представление калькулятора формул."""

    def setUp(self):
        self.client = Client()

    def test_page_renders_default_category(self):
        response = self.client.get("/formula/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Площадь круга")

    def test_category_switch(self):
        response = self.client.get("/formula/?category=finance")
        self.assertContains(response, "простые проценты")

    def test_post_computes_and_saves(self):
        response = self.client.post(
            "/formula/?category=geometry&formula=circle_area",
            {"r": "5", "unit": "cm", "formula": "circle_area"},
        )
        self.assertContains(response, "78.54 см²")
        record = Calculation.objects.get(task_type="formula")
        self.assertEqual(record.formula_id, "circle_area")
        self.assertEqual(record.category, "geometry")

    def test_post_division_by_zero(self):
        response = self.client.post(
            "/formula/?category=physics&formula=ohm_i",
            {"U": "10", "R": "0", "formula": "ohm_i"},
        )
        self.assertContains(response, "Деление на ноль")
        self.assertEqual(Calculation.objects.count(), 0)

    def test_open_from_history(self):
        record = Calculation.objects.create(
            task_type="formula",
            category="finance",
            formula_id="compound_interest",
            inputs={"values": {"P": "10000", "r": "5", "t": "3"}},
            summary="Вклад: сложные проценты",
        )
        response = self.client.get(f"/formula/?load={record.pk}")
        self.assertContains(response, "11576.25")
        self.assertContains(response, "сложные проценты")


class HistoryViewTests(TestCase):
    """История вычислений: список, открытие, удаление."""

    def setUp(self):
        self.client = Client()

    def test_empty_history(self):
        response = self.client.get("/history/")
        self.assertContains(response, "История пуста")

    def test_history_lists_records(self):
        Calculation.objects.create(
            task_type="quadratic",
            inputs={"a": 1, "b": -3, "c": 2},
            summary="a = 1, b = -3, c = 2",
        )
        response = self.client.get("/history/")
        self.assertContains(response, "Квадратное уравнение")
        self.assertContains(response, "Открыть")
        self.assertContains(response, "Удалить")

    def test_delete_record(self):
        record = Calculation.objects.create(
            task_type="quadratic",
            inputs={"a": 1, "b": 0, "c": 0},
            summary="a = 1, b = 0, c = 0",
        )
        self.assertEqual(Calculation.objects.count(), 1)
        response = self.client.post(f"/history/{record.pk}/delete/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_get_not_allowed_to_remove(self):
        record = Calculation.objects.create(
            task_type="quadratic",
            inputs={},
            summary="запись",
        )
        self.client.get(f"/history/{record.pk}/delete/")
        self.assertEqual(Calculation.objects.count(), 1)
