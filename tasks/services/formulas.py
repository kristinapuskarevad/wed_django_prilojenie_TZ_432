"""
Реестр формул калькулятора: геометрия, физика, финансы (по 6 формул).

Каждая формула описывает:
- поля ввода (ключ, подпись);
- способ валидации (математические проверки: положительность,
  деление на ноль, неравенство треугольника и т.д.);
- функцию compute() — пошаговое решение, итоговое значение с единицами
  измерения и параметры визуализации (чертёж фигуры или график).
"""

import math
from dataclasses import dataclass, field

from .quadratic import fmt


class FormulaError(Exception):
    """Ошибка вычисления по формуле (валидация исходных данных)."""

    def __init__(self, message: str, field: str | None = None):
        super().__init__(message)
        self.field = field


# ---------------------------------------------------------------------------
# Единицы измерения
# ---------------------------------------------------------------------------

CATEGORIES = {
    "geometry": "Геометрия",
    "physics": "Физика",
    "finance": "Финансы",
}

GEOMETRY_UNITS = {
    "cm": {"length": "см", "area": "см²"},
    "m": {"length": "м", "area": "м²"},
}

MOTION_UNITS = {
    "si": {"dist": "м", "time": "с", "speed": "м/с"},
    "kmh": {"dist": "км", "time": "ч", "speed": "км/ч"},
}

UNIT_CHOICES = {
    "geometry": [("cm", "см"), ("m", "м")],
    "motion": [("si", "СИ: м, с, м/с"), ("kmh", "км, ч, км/ч")],
}


@dataclass
class Field:
    """Числовое поле ввода формулы."""

    key: str
    label: str


@dataclass
class Formula:
    """Описание вычислимой формулы."""

    id: str
    category: str
    name: str
    formula_text: str
    fields: list
    unit_mode: str | None = None      # "geometry" | "motion" | None
    validate: object = None            # callable(values) -> None | raise FormulaError
    compute: object = None             # callable(values, ctx) -> dict


def _positive(values: dict, keys: dict[str, str]) -> None:
    """Проверяет, что перечисленные поля строго положительны."""
    for key, label in keys.items():
        if values[key] <= 0:
            raise FormulaError(f"{label} должна быть больше 0", field=key)


def _non_negative(values: dict, keys: dict[str, str]) -> None:
    for key, label in keys.items():
        if values[key] < 0:
            raise FormulaError(f"{label} не может быть отрицательной", field=key)


# ---------------------------------------------------------------------------
# Геометрия
# ---------------------------------------------------------------------------


def _circle(values, ctx):
    r = values["r"]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    return r, units


def circle_area_validate(values):
    _positive(values, {"r": "Радиус"})


def circle_area_compute(values, ctx):
    r, units = _circle(values, ctx)
    s = math.pi * r * r
    return {
        "steps": [
            f"S = π·r² = π · {fmt(r)}²",
            f"S = 3.14159 · {fmt(r * r)} = {fmt(s)} {units['area']}",
        ],
        "results": [f"S = {fmt(s)} {units['area']}"],
        "value": s,
        "chart": {
            "kind": "circle",
            "r": r,
            "radius_label": f"r = {fmt(r)} {units['length']}",
            "title": "Чертёж: круг в масштабе",
        },
    }


def circle_perimeter_validate(values):
    _positive(values, {"r": "Радиус"})


def circle_perimeter_compute(values, ctx):
    r, units = _circle(values, ctx)
    c = 2 * math.pi * r
    return {
        "steps": [
            f"C = 2·π·r = 2 · 3.14159 · {fmt(r)}",
            f"C = {fmt(c)} {units['length']}",
        ],
        "results": [f"C = {fmt(c)} {units['length']}"],
        "value": c,
        "chart": {
            "kind": "circle",
            "r": r,
            "radius_label": f"r = {fmt(r)} {units['length']}",
            "title": "Чертёж: круг в масштабе",
        },
    }


def rect_area_validate(values):
    _positive(values, {"a": "Сторона a", "b": "Сторона b"})


def rect_area_compute(values, ctx):
    a, b = values["a"], values["b"]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    s = a * b
    return {
        "steps": [
            f"S = a·b = {fmt(a)} · {fmt(b)}",
            f"S = {fmt(s)} {units['area']}",
        ],
        "results": [f"S = {fmt(s)} {units['area']}"],
        "value": s,
        "chart": {
            "kind": "rect",
            "a": a,
            "b": b,
            "a_label": f"a = {fmt(a)} {units['length']}",
            "b_label": f"b = {fmt(b)} {units['length']}",
            "title": "Чертёж: прямоугольник в масштабе",
        },
    }


def rect_perimeter_validate(values):
    _positive(values, {"a": "Сторона a", "b": "Сторона b"})


def rect_perimeter_compute(values, ctx):
    a, b = values["a"], values["b"]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    p = 2 * (a + b)
    return {
        "steps": [
            f"P = 2·(a + b) = 2·({fmt(a)} + {fmt(b)})",
            f"P = 2 · {fmt(a + b)} = {fmt(p)} {units['length']}",
        ],
        "results": [f"P = {fmt(p)} {units['length']}"],
        "value": p,
        "chart": {
            "kind": "rect",
            "a": a,
            "b": b,
            "a_label": f"a = {fmt(a)} {units['length']}",
            "b_label": f"b = {fmt(b)} {units['length']}",
            "title": "Чертёж: прямоугольник в масштабе",
        },
    }


def _triangle_validate(values):
    _positive(values, {"a": "Сторона a", "b": "Сторона b", "c": "Сторона c"})
    a, b, c = values["a"], values["b"], values["c"]
    if a + b <= c or a + c <= b or b + c <= a:
        raise FormulaError(
            "Треугольник с такими сторонами не существует: каждая сторона "
            "должна быть меньше суммы двух других"
        )


def triangle_area_compute(values, ctx):
    a, b, c = values["a"], values["b"], values["c"]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    p = (a + b + c) / 2
    s = math.sqrt(p * (p - a) * (p - b) * (p - c))
    return {
        "steps": [
            f"p = (a + b + c)/2 = ({fmt(a)} + {fmt(b)} + {fmt(c)})/2 = {fmt(p)} {units['length']}",
            f"S = √(p·(p-a)·(p-b)·(p-c)) = √({fmt(p)}·{fmt(p - a)}·{fmt(p - b)}·{fmt(p - c)})",
            f"S = √{fmt(p * (p - a) * (p - b) * (p - c))} = {fmt(s)} {units['area']}",
        ],
        "results": [f"S = {fmt(s)} {units['area']}"],
        "value": s,
        "chart": _triangle_chart(a, b, c, units, "Чертёж: треугольник в масштабе"),
    }


def triangle_perimeter_compute(values, ctx):
    a, b, c = values["a"], values["b"], values["c"]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    p = a + b + c
    return {
        "steps": [
            f"P = a + b + c = {fmt(a)} + {fmt(b)} + {fmt(c)}",
            f"P = {fmt(p)} {units['length']}",
        ],
        "results": [f"P = {fmt(p)} {units['length']}"],
        "value": p,
        "chart": _triangle_chart(a, b, c, units, "Чертёж: треугольник в масштабе"),
    }


def _triangle_chart(a, b, c, units, title):
    return {
        "kind": "triangle",
        "a": a,
        "b": b,
        "c": c,
        "a_label": f"a = {fmt(a)} {units['length']}",
        "b_label": f"b = {fmt(b)} {units['length']}",
        "c_label": f"c = {fmt(c)} {units['length']}",
        "title": title,
    }


# ---------------------------------------------------------------------------
# Физика
# ---------------------------------------------------------------------------


def speed_validate(values):
    _non_negative(values, {"s": "Длина пути"})
    _positive(values, {"t": "Время"})


def speed_compute(values, ctx):
    s, t = values["s"], values["t"]
    units = MOTION_UNITS[ctx.get("unit_system", "si")]
    v = s / t
    return {
        "steps": [
            f"v = s / t = {fmt(s)} / {fmt(t)}",
            f"v = {fmt(v)} {units['speed']}",
        ],
        "results": [f"v = {fmt(v)} {units['speed']}"],
        "value": v,
        "chart": _motion_chart(v, units, "График: путь от времени"),
    }


def time_validate(values):
    _non_negative(values, {"s": "Длина пути"})
    _positive(values, {"v": "Скорость"})


def time_compute(values, ctx):
    s, v = values["s"], values["v"]
    units = MOTION_UNITS[ctx.get("unit_system", "si")]
    t = s / v
    return {
        "steps": [
            f"t = s / v = {fmt(s)} / {fmt(v)}",
            f"t = {fmt(t)} {units['time']}",
        ],
        "results": [f"t = {fmt(t)} {units['time']}"],
        "value": t,
        "chart": _motion_chart(v, units, "График: путь от времени"),
    }


def distance_validate(values):
    _positive(values, {"v": "Скорость", "t": "Время"})


def distance_compute(values, ctx):
    v, t = values["v"], values["t"]
    units = MOTION_UNITS[ctx.get("unit_system", "si")]
    s = v * t
    return {
        "steps": [
            f"s = v·t = {fmt(v)} · {fmt(t)}",
            f"s = {fmt(s)} {units['dist']}",
        ],
        "results": [f"s = {fmt(s)} {units['dist']}"],
        "value": s,
        "chart": _motion_chart(v, units, "График: путь от времени"),
    }


def _motion_chart(v, units, title):
    """График пути от времени s(t) = v·t при найденной скорости."""
    points = []
    for i in range(9):
        tt = i * 1.0
        points.append((tt, v * tt))
    return {
        "kind": "line",
        "points": points,
        "x_label": f"t, {units['time']}",
        "y_label": f"s, {units['dist']}",
        "title": title,
    }


def ohm_u_validate(values):
    _non_negative(values, {"I": "Сила тока", "R": "Сопротивление"})


def ohm_u_compute(values, ctx):
    i, r = values["I"], values["R"]
    u = i * r
    return {
        "steps": [
            f"U = I·R = {fmt(i)} · {fmt(r)}",
            f"U = {fmt(u)} В",
        ],
        "results": [f"U = {fmt(u)} В"],
        "value": u,
        "chart": _ohm_chart(i, u, "График: зависимость U(I)"),
    }


def ohm_i_validate(values):
    _non_negative(values, {"U": "Напряжение"})
    if values["R"] == 0:
        raise FormulaError("Деление на ноль: сопротивление не может быть равно 0", field="R")


def ohm_i_compute(values, ctx):
    u, r = values["U"], values["R"]
    i = u / r
    return {
        "steps": [
            f"I = U / R = {fmt(u)} / {fmt(r)}",
            f"I = {fmt(i)} А",
        ],
        "results": [f"I = {fmt(i)} А"],
        "value": i,
        "chart": _ohm_chart(i, u, "График: зависимость U(I)"),
    }


def ohm_r_validate(values):
    _non_negative(values, {"U": "Напряжение"})
    if values["I"] == 0:
        raise FormulaError("Деление на ноль: сила тока не может быть равна 0", field="I")


def ohm_r_compute(values, ctx):
    u, i = values["U"], values["I"]
    r = u / i
    return {
        "steps": [
            f"R = U / I = {fmt(u)} / {fmt(i)}",
            f"R = {fmt(r)} Ом",
        ],
        "results": [f"R = {fmt(r)} Ом"],
        "value": r,
        "chart": _ohm_chart(i, u, "График: зависимость U(I)"),
    }


def _ohm_chart(i, u, title):
    """Линейная зависимость U(I) = R·I (R — найденное сопротивление)."""
    r = u / i if i else 0
    points = [(k * i / 8, r * k * i / 8) for k in range(9)]
    return {
        "kind": "line",
        "points": points,
        "x_label": "I, А",
        "y_label": "U, В",
        "title": title,
    }


# ---------------------------------------------------------------------------
# Финансы
# ---------------------------------------------------------------------------


def _deposit_validate(values):
    _positive(values, {"P": "Сумма вклада", "t": "Срок"})
    _non_negative(values, {"r": "Ставка"})


def simple_interest_compute(values, ctx):
    p, r, t = values["P"], values["r"], values["t"]
    fv = p * (1 + r / 100 * t)
    return {
        "steps": [
            f"FV = P·(1 + r/100·t) = {fmt(p)}·(1 + {fmt(r)}/100 · {fmt(t)})",
            f"FV = {fmt(p)} · {fmt(1 + r / 100 * t)} = {fmt(fv)} руб.",
        ],
        "results": [f"FV = {fmt(fv)} руб."],
        "value": fv,
        "chart": _deposit_chart(
            lambda k: p * (1 + r / 100 * k), t, "График: рост суммы по годам"
        ),
    }


def compound_interest_compute(values, ctx):
    p, r, t = values["P"], values["r"], values["t"]
    growth = 1 + r / 100
    fv = p * growth ** t
    power = fmt(t) if t == int(t) else fmt(t)
    return {
        "steps": [
            f"FV = P·(1 + r/100)^t = {fmt(p)}·(1 + {fmt(r)}/100)^{power}",
            f"FV = {fmt(p)} · {fmt(growth)}^{power} = {fmt(fv)} руб.",
        ],
        "results": [f"FV = {fmt(fv)} руб."],
        "value": fv,
        "chart": _deposit_chart(
            lambda k: p * growth ** k, t, "График: рост суммы по годам (капитализация)"
        ),
    }


def _deposit_chart(func, t, title):
    """Точки FV(k) по годам от 0 до t (если t дробное — до ceil(t))."""
    last = int(t) if t == int(t) else math.ceil(t)
    last = max(last, 1)
    points = [(float(k), func(float(k))) for k in range(last + 1)]
    return {
        "kind": "line",
        "points": points,
        "x_label": "t, лет",
        "y_label": "FV, руб.",
        "title": title,
    }


def discount_validate(values):
    _positive(values, {"P": "Цена"})
    if not 0 <= values["d"] <= 100:
        raise FormulaError("Скидка должна быть в диапазоне от 0 до 100%", field="d")


def discount_compute(values, ctx):
    p, d = values["P"], values["d"]
    final = p * (1 - d / 100)
    saved = p * d / 100
    return {
        "steps": [
            f"Итог = P·(1 - d/100) = {fmt(p)}·(1 - {fmt(d)}/100) = {fmt(final)} руб.",
            f"Экономия = P·d/100 = {fmt(p)} · {fmt(d)}/100 = {fmt(saved)} руб.",
        ],
        "results": [f"Цена со скидкой = {fmt(final)} руб.", f"Экономия = {fmt(saved)} руб."],
        "value": final,
        "chart": {
            "kind": "line",
            "points": [(k * d / 8, p * (1 - (k * d / 8) / 100)) for k in range(9)],
            "x_label": "d, %",
            "y_label": "Цена, руб.",
            "title": "График: цена от размера скидки",
        },
    }


def vat_validate(values):
    _positive(values, {"P": "Сумма"})
    _non_negative(values, {"n": "Ставка НДС"})


def vat_compute(values, ctx):
    p, n = values["P"], values["n"]
    vat_amount = p * n / 100
    total = p * (1 + n / 100)
    return {
        "steps": [
            f"НДС = P·n/100 = {fmt(p)} · {fmt(n)}/100 = {fmt(vat_amount)} руб.",
            f"Сумма с НДС = P·(1 + n/100) = {fmt(p)} · {fmt(1 + n / 100)} = {fmt(total)} руб.",
        ],
        "results": [f"НДС = {fmt(vat_amount)} руб.", f"Сумма с НДС = {fmt(total)} руб."],
        "value": total,
        "chart": {
            "kind": "line",
            "points": [(k * n / 8, p * (1 + (k * n / 8) / 100)) for k in range(9)],
            "x_label": "n, %",
            "y_label": "Сумма, руб.",
            "title": "График: сумма от ставки НДС",
        },
    }


# ---------------------------------------------------------------------------
# Реестр формул
# ---------------------------------------------------------------------------

FORMULAS: list[Formula] = [
    Formula(
        id="circle_area",
        category="geometry",
        name="Площадь круга",
        formula_text="S = π·r²",
        fields=[Field("r", "Радиус r")],
        unit_mode="geometry",
        validate=circle_area_validate,
        compute=circle_area_compute,
    ),
    Formula(
        id="circle_perimeter",
        category="geometry",
        name="Длина окружности",
        formula_text="C = 2·π·r",
        fields=[Field("r", "Радиус r")],
        unit_mode="geometry",
        validate=circle_perimeter_validate,
        compute=circle_perimeter_compute,
    ),
    Formula(
        id="rect_area",
        category="geometry",
        name="Площадь прямоугольника",
        formula_text="S = a·b",
        fields=[Field("a", "Сторона a"), Field("b", "Сторона b")],
        unit_mode="geometry",
        validate=rect_area_validate,
        compute=rect_area_compute,
    ),
    Formula(
        id="rect_perimeter",
        category="geometry",
        name="Периметр прямоугольника",
        formula_text="P = 2·(a + b)",
        fields=[Field("a", "Сторона a"), Field("b", "Сторона b")],
        unit_mode="geometry",
        validate=rect_perimeter_validate,
        compute=rect_perimeter_compute,
    ),
    Formula(
        id="triangle_area",
        category="geometry",
        name="Площадь треугольника (Герона)",
        formula_text="S = √(p·(p-a)·(p-b)·(p-c)),  p = (a+b+c)/2",
        fields=[Field("a", "Сторона a"), Field("b", "Сторона b"), Field("c", "Сторона c")],
        unit_mode="geometry",
        validate=_triangle_validate,
        compute=triangle_area_compute,
    ),
    Formula(
        id="triangle_perimeter",
        category="geometry",
        name="Периметр треугольника",
        formula_text="P = a + b + c",
        fields=[Field("a", "Сторона a"), Field("b", "Сторона b"), Field("c", "Сторона c")],
        unit_mode="geometry",
        validate=_triangle_validate,
        compute=triangle_perimeter_compute,
    ),
    Formula(
        id="speed",
        category="physics",
        name="Скорость",
        formula_text="v = s / t",
        fields=[Field("s", "Путь s"), Field("t", "Время t")],
        unit_mode="motion",
        validate=speed_validate,
        compute=speed_compute,
    ),
    Formula(
        id="time",
        category="physics",
        name="Время",
        formula_text="t = s / v",
        fields=[Field("s", "Путь s"), Field("v", "Скорость v")],
        unit_mode="motion",
        validate=time_validate,
        compute=time_compute,
    ),
    Formula(
        id="distance",
        category="physics",
        name="Путь",
        formula_text="s = v·t",
        fields=[Field("v", "Скорость v"), Field("t", "Время t")],
        unit_mode="motion",
        validate=distance_validate,
        compute=distance_compute,
    ),
    Formula(
        id="ohm_u",
        category="physics",
        name="Закон Ома: напряжение",
        formula_text="U = I·R",
        fields=[Field("I", "Сила тока I, А"), Field("R", "Сопротивление R, Ом")],
        validate=ohm_u_validate,
        compute=ohm_u_compute,
    ),
    Formula(
        id="ohm_i",
        category="physics",
        name="Закон Ома: сила тока",
        formula_text="I = U / R",
        fields=[Field("U", "Напряжение U, В"), Field("R", "Сопротивление R, Ом")],
        validate=ohm_i_validate,
        compute=ohm_i_compute,
    ),
    Formula(
        id="ohm_r",
        category="physics",
        name="Закон Ома: сопротивление",
        formula_text="R = U / I",
        fields=[Field("U", "Напряжение U, В"), Field("I", "Сила тока I, А")],
        validate=ohm_r_validate,
        compute=ohm_r_compute,
    ),
    Formula(
        id="simple_interest",
        category="finance",
        name="Вклад: простые проценты",
        formula_text="FV = P·(1 + r/100·t)",
        fields=[
            Field("P", "Сумма вклада P, руб."),
            Field("r", "Ставка r, % годовых"),
            Field("t", "Срок t, лет"),
        ],
        validate=_deposit_validate,
        compute=simple_interest_compute,
    ),
    Formula(
        id="compound_interest",
        category="finance",
        name="Вклад: сложные проценты",
        formula_text="FV = P·(1 + r/100)^t",
        fields=[
            Field("P", "Сумма вклада P, руб."),
            Field("r", "Ставка r, % годовых"),
            Field("t", "Срок t, лет"),
        ],
        validate=_deposit_validate,
        compute=compound_interest_compute,
    ),
    Formula(
        id="discount",
        category="finance",
        name="Цена со скидкой",
        formula_text="Итог = P·(1 - d/100)",
        fields=[Field("P", "Цена P, руб."), Field("d", "Скидка d, %")],
        validate=discount_validate,
        compute=discount_compute,
    ),
    Formula(
        id="vat",
        category="finance",
        name="НДС",
        formula_text="НДС = P·n/100,  сумма с НДС = P·(1 + n/100)",
        fields=[Field("P", "Сумма P, руб."), Field("n", "Ставка НДС n, %")],
        validate=vat_validate,
        compute=vat_compute,
    ),
]

_FORMULAS_BY_ID = {f.id: f for f in FORMULAS}


def get_formula(formula_id: str | None) -> Formula | None:
    """Возвращает формулу по идентификатору или None."""
    if not formula_id:
        return None
    return _FORMULAS_BY_ID.get(formula_id)


def formulas_by_category(category: str) -> list[Formula]:
    """Список формул выбранной категории."""
    return [f for f in FORMULAS if f.category == category]


def default_formula(category: str) -> Formula:
    """Первая формула категории (используется при открытии страницы)."""
    return formulas_by_category(category)[0]


def build_formula_summary(formula: Formula, values: dict, ctx: dict) -> str:
    """Краткая сводка входных данных для таблицы истории."""
    parts = [formula.name]
    units = GEOMETRY_UNITS[ctx.get("unit", "cm")]
    motion = MOTION_UNITS[ctx.get("unit_system", "si")]
    for fld in formula.fields:
        key = fld.key
        label = fld.label.split(",")[0]
        if key in ("I", "R"):
            unit = "А" if key == "I" else "Ом"
        elif key == "U":
            unit = "В"
        elif key in ("P",):
            unit = "руб."
        elif key in ("r",) and formula.unit_mode == "geometry":
            unit = units["length"]
        elif key in ("a", "b", "c") and formula.unit_mode == "geometry":
            unit = units["length"]
        elif key in ("s",) and formula.unit_mode == "motion":
            unit = motion["dist"]
        elif key in ("t",) and formula.unit_mode == "motion":
            unit = motion["time"]
        elif key in ("v",) and formula.unit_mode == "motion":
            unit = motion["speed"]
        elif key in ("d", "n", "r"):
            unit = "%"
        elif key == "t":
            unit = "г."
        else:
            unit = ""
        value = fmt(values[key])
        parts.append(f"{key} = {value}{f' {unit}' if unit else ''}")
    return ", ".join(parts)[:255]
