"""
Вычисление квадратного уравнения a·x² + b·x + c = 0.

Возвращает дискриминант, корни (если есть), координаты вершины параболы
и пошаговое решение с подстановкой чисел.
"""

import math
from dataclasses import dataclass, field


def fmt(value: float, digits: int = 2) -> str:
    """Форматирует число без хвостовых нулей: 78.50 -> 78.5, 6.00 -> 6."""
    if value is None:
        return ""
    if value == int(value) and abs(value) < 1e15:
        return str(int(value))
    text = f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return text if text not in ("", "-0") else "0"


@dataclass
class QuadraticResult:
    a: float
    b: float
    c: float
    d: float                      # дискриминант
    roots: list = field(default_factory=list)   # корни (0, 1 или 2 значения)
    vertex_x: float = 0.0
    vertex_y: float = 0.0
    steps: list = field(default_factory=list)
    headline: str = ""

    @property
    def root_count(self) -> int:
        return len(self.roots)


def _signed(value: float, first: bool = False) -> str:
    """Число со знаком для красивой записи уравнения: -3, +2, 0."""
    text = fmt(value)
    if first:
        return text
    return f"- {text[1:]}" if text.startswith("-") else f"+ {text}"


def equation_text(a: float, b: float, c: float) -> str:
    """Строковое представление уравнения, например «x² − 3x + 2 = 0»."""
    parts = []
    parts.append(f"{fmt(a)}x²" if a != 1 else "x²")
    parts.append(_signed(b) + "x" if b else "")
    parts.append(_signed(c) if c else "")
    return " ".join(p for p in parts if p) + " = 0"


def solve_quadratic(a: float, b: float, c: float) -> QuadraticResult:
    """Решает квадратное уравнение и формирует пошаговое решение."""
    d = b * b - 4 * a * c
    vertex_x = -b / (2 * a)
    vertex_y = -d / (4 * a)

    steps = [f"Уравнение: {equation_text(a, b, c)}",
             f"D = b² - 4ac = ({fmt(b)})² - 4·{fmt(a)}·{fmt(c)} = {fmt(d)}"]

    roots: list = []
    if d > 0:
        sqrt_d = math.sqrt(d)
        x1 = (-b - sqrt_d) / (2 * a)
        x2 = (-b + sqrt_d) / (2 * a)
        roots = [x1, x2]
        steps.append(f"√D = √{fmt(d)} = {fmt(sqrt_d)}")
        steps.append(
            f"x₁ = ({fmt(-b)} - √{fmt(d)})/(2·{fmt(a)}) = {fmt(x1)}"
        )
        steps.append(
            f"x₂ = ({fmt(-b)} + √{fmt(d)})/(2·{fmt(a)}) = {fmt(x2)}"
        )
        headline = f"Корни: x₁ = {fmt(x1)}, x₂ = {fmt(x2)}"
    elif d == 0:
        x = -b / (2 * a)
        roots = [x]
        steps.append(f"x = -b/(2a) = {fmt(-b)}/(2·{fmt(a)}) = {fmt(x)}")
        headline = f"Единственный корень: x = {fmt(x)}"
    else:
        steps.append("D < 0 — действительных корней нет")
        headline = "Действительных корней нет"

    steps.append(f"x₀ = -b/(2a) = {fmt(-b)}/(2·{fmt(a)}) = {fmt(vertex_x)}")
    steps.append(f"y₀ = -D/(4a) = {fmt(-d)}/(4·{fmt(a)}) = {fmt(vertex_y)}")

    return QuadraticResult(
        a=a, b=b, c=c, d=d, roots=roots,
        vertex_x=vertex_x, vertex_y=vertex_y,
        steps=steps, headline=headline,
    )
