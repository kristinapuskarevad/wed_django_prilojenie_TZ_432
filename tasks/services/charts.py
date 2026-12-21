"""
Генерация SVG-визуализаций (без внешних библиотек):

- parabola_chart  — график параболы с корнями и вершиной;
- figure_chart    — схематичный чертёж фигуры в масштабе с подписями;
- line_chart      — график зависимости (рост вклада, путь от времени и т.п.).
"""

import html
import math

from .quadratic import fmt

# Единая цветовая схема сервиса — зелёная.
ACCENT = "#16a34a"      # основной (парабола, контуры фигур, линии графиков)
ACCENT_SOFT = "#f0fdf4"  # мягкая заливка
GRID = "#e2e8f0"         # сетка
AXIS = "#334155"         # оси
TEXT = "#334155"         # подписи
ROOT = "#dc2626"         # корни (красный)
VERTEX = "#047857"       # вершина (тёмно-зелёный)


def _esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def _nice_ticks(low: float, high: float, target: int = 6) -> list[float]:
    """Подбирает «красивые» деления оси: 1-2-5 на порядок."""
    if high <= low:
        high = low + 1
    raw = (high - low) / target
    magnitude = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    norm = raw / magnitude
    if norm < 1.5:
        step = 1
    elif norm < 3.5:
        step = 2
    elif norm < 7.5:
        step = 5
    else:
        step = 10
    step *= magnitude
    first = math.ceil(low / step) * step
    count = int(math.floor((high - first) / step))
    return [first + i * step for i in range(count + 1)]


# ---------------------------------------------------------------------------
# График параболы
# ---------------------------------------------------------------------------


def parabola_chart(
    a: float,
    b: float,
    c: float,
    roots: list,
    vertex_x: float,
    vertex_y: float,
) -> str:
    """SVG-график параболы с отмеченными корнями и вершиной."""
    width, height = 640, 430
    left, right, top, bottom = 52, 18, 18, 36
    plot_w, plot_h = width - left - right, height - top - bottom

    # Диапазон по X: симметрично вокруг вершины, чтобы вошли корни.
    if len(roots) == 2:
        span = abs(roots[1] - roots[0])
        half = max(span * 1.6, 1.0)
    else:
        half = 4.0
    x_min, x_max = vertex_x - half, vertex_x + half

    samples = 200
    step_x = (x_max - x_min) / samples
    points = []
    for i in range(samples + 1):
        x = x_min + i * step_x
        points.append((x, a * x * x + b * x + c))

    ys = [y for _, y in points] + [vertex_y, 0.0]
    y_min, y_max = min(ys), max(ys)
    pad_y = (y_max - y_min) * 0.12 or 1.0
    y_min, y_max = y_min - pad_y, y_max + pad_y

    def px(x):
        return left + (x - x_min) / (x_max - x_min) * plot_w

    def py(y):
        return top + (y_max - y) / (y_max - y_min) * plot_h

    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="График параболы" xmlns="http://www.w3.org/2000/svg">'
    ]

    # Сетка и деления.
    for tx in _nice_ticks(x_min, x_max):
        gx, label = px(tx), fmt(tx)
        parts.append(f'<line x1="{gx:.1f}" y1="{top}" x2="{gx:.1f}" '
                     f'y2="{height - bottom}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{height - bottom + 16}" text-anchor="middle" '
                     f'font-size="11" fill="{TEXT}">{_esc(label)}</text>')
    for ty in _nice_ticks(y_min, y_max):
        gy, label = py(ty), fmt(ty)
        parts.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{width - right}" '
                     f'y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{left - 8}" y="{gy + 4:.1f}" text-anchor="end" '
                     f'font-size="11" fill="{TEXT}">{_esc(label)}</text>')

    # Оси координат (если попадают в диапазон).
    if x_min <= 0 <= x_max:
        parts.append(f'<line x1="{px(0):.1f}" y1="{top}" x2="{px(0):.1f}" '
                     f'y2="{height - bottom}" stroke="{AXIS}" stroke-width="1.5"/>')
    if y_min <= 0 <= y_max:
        parts.append(f'<line x1="{left}" y1="{py(0):.1f}" x2="{width - right}" '
                     f'y2="{py(0):.1f}" stroke="{AXIS}" stroke-width="1.5"/>')
    parts.append(f'<text x="{width - right}" y="{py(0) - 8:.1f}" text-anchor="end" '
                 f'font-size="12" fill="{TEXT}">x</text>')
    parts.append(f'<text x="{px(0) + 8:.1f}" y="{top + 12}" font-size="12" '
                 f'fill="{TEXT}">y</text>')

    # Кривая параболы.
    path = " ".join(
        f"{'M' if i == 0 else 'L'}{px(x):.1f},{py(y):.1f}" for i, (x, y) in enumerate(points)
    )
    parts.append(f'<path d="{path}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>')

    # Корни — красные точки с подписями.
    if roots:
        zero_y = py(0)
        for i, root in enumerate(roots[:2]):
            rx = px(root)
            parts.append(f'<circle cx="{rx:.1f}" cy="{zero_y:.1f}" r="5" '
                         f'fill="{ROOT}"/>')
            anchor = "middle" if len(roots) == 1 else ("end" if i == 0 else "start")
            dx = 0 if len(roots) == 1 else (-10 if i == 0 else 10)
            label = f"x{chr(0x2081 + i)} = {fmt(root)}"
            parts.append(
                f'<text x="{rx + dx:.1f}" y="{zero_y + 20:.1f}" text-anchor="{anchor}" '
                f'font-size="12" font-weight="600" fill="{ROOT}">{_esc(label)}</text>'
            )

    # Вершина — зелёная точка с подписью.
    vx, vy = px(vertex_x), py(vertex_y)
    parts.append(f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="5" fill="{VERTEX}"/>')
    vertex_label = f"({fmt(vertex_x)}; {fmt(vertex_y)})"
    v_anchor_dy = 22 if a > 0 else -14
    parts.append(
        f'<text x="{vx:.1f}" y="{vy + v_anchor_dy:.1f}" text-anchor="middle" '
        f'font-size="12" font-weight="600" fill="{VERTEX}">{_esc(vertex_label)}</text>'
    )

    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Чертежи геометрических фигур
# ---------------------------------------------------------------------------


def figure_chart(chart: dict) -> str:
    """SVG-чертёж фигуры в масштабе: круг, прямоугольник или треугольник."""
    kind = chart.get("kind")
    if kind == "circle":
        return _circle_chart(chart)
    if kind == "rect":
        return _rect_chart(chart)
    if kind == "triangle":
        return _triangle_chart(chart)
    return ""


def _figure_canvas(width: float, height: float) -> tuple:
    """Общая рамка холста чертежа."""
    return (
        f'<svg viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
        f'xmlns="http://www.w3.org/2000/svg">',
        f"</svg>",
    )


def _circle_chart(chart: dict) -> str:
    width, height = 420, 330
    open_svg, close_svg = _figure_canvas(width, height)
    cx, cy = width / 2, height / 2
    r_px = min(width, height) / 2 - 46

    parts = [open_svg]
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_px:.1f}" fill="{ACCENT_SOFT}" '
                 f'stroke="{ACCENT}" stroke-width="2.5"/>')
    # Радиус под углом 35° к горизонтали.
    angle = math.radians(-35)
    rx, ry = cx + r_px * math.cos(angle), cy + r_px * math.sin(angle)
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{rx:.1f}" y2="{ry:.1f}" '
                 f'stroke="{VERTEX}" stroke-width="2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{AXIS}"/>')
    # Подпись радиуса — вдоль линии.
    mid_x, mid_y = (cx + rx) / 2, (cy + ry) / 2
    parts.append(
        f'<text x="{mid_x - 6:.1f}" y="{mid_y - 8:.1f}" text-anchor="end" '
        f'font-size="13" font-weight="600" fill="{TEXT}">{_esc(chart["radius_label"])}</text>'
    )
    parts.append(f'<text x="{cx}" y="{cy - 8}" text-anchor="middle" font-size="12" '
                 f'fill="{AXIS}">O</text>')
    parts.append(close_svg)
    return "".join(parts)


def _rect_chart(chart: dict) -> str:
    width, height = 420, 330
    open_svg, close_svg = _figure_canvas(width, height)
    a, b = chart["a"], chart["b"]
    pad_x, pad_y = 60, 44
    scale = min((width - 2 * pad_x) / a, (height - 2 * pad_y) / b)
    w, h = a * scale, b * scale
    x, y = (width - w) / 2, (height - h) / 2

    parts = [open_svg]
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'fill="{ACCENT_SOFT}" stroke="{ACCENT}" stroke-width="2.5"/>')
    parts.append(
        f'<text x="{x + w / 2:.1f}" y="{y + h + 22:.1f}" text-anchor="middle" '
        f'font-size="13" font-weight="600" fill="{TEXT}">{_esc(chart["a_label"])}</text>'
    )
    label_x, label_y = x + w + 16, y + h / 2
    parts.append(
        f'<text x="{label_x:.1f}" y="{label_y:.1f}" text-anchor="middle" font-size="13" '
        f'font-weight="600" fill="{TEXT}" transform="rotate(-90, {label_x:.1f}, '
        f'{label_y:.1f})">{_esc(chart["b_label"])}</text>'
    )
    parts.append(close_svg)
    return "".join(parts)


def _triangle_chart(chart: dict) -> str:
    width, height = 420, 330
    open_svg, close_svg = _figure_canvas(width, height)
    a, b, c = chart["a"], chart["b"], chart["c"]  # a = BC, b = CA, c = AB

    # Координаты фигуры: A(0,0), B(c,0), C — из длин сторон.
    xc = (b * b + c * c - a * a) / (2 * c)
    h = math.sqrt(max(b * b - xc * xc, 0.0))
    raw = [(0.0, 0.0), (c, 0.0), (xc, h)]

    pad_x, pad_y = 62, 46
    scale = min((width - 2 * pad_x) / c, (height - 2 * pad_y) / max(h, 1e-9))
    cx_shift = (width - c * scale) / 2
    cy_shift = (height - h * scale) / 2

    def tx(point):
        return cx_shift + point[0] * scale, cy_shift + h * scale - point[1] * scale

    a_pt, b_pt, c_pt = tx(raw[0]), tx(raw[1]), tx(raw[2])
    centroid = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3, (a_pt[1] + b_pt[1] + c_pt[1]) / 3)

    parts = [open_svg]
    parts.append(
        f'<polygon points="{a_pt[0]:.1f},{a_pt[1]:.1f} {b_pt[0]:.1f},{b_pt[1]:.1f} '
        f'{c_pt[0]:.1f},{c_pt[1]:.1f}" fill="{ACCENT_SOFT}" stroke="{ACCENT}" '
        f'stroke-width="2.5"/>'
    )

    # Подписи сторон: a = BC, b = CA, c = AB; смещение — наружу от центра.
    for (p1, p2, label) in (
        (b_pt, c_pt, chart["a_label"]),
        (c_pt, a_pt, chart["b_label"]),
        (a_pt, b_pt, chart["c_label"]),
    ):
        mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        dx, dy = mid[0] - centroid[0], mid[1] - centroid[1]
        norm = math.hypot(dx, dy) or 1.0
        lx = mid[0] + dx / norm * 26
        ly = mid[1] + dy / norm * 26 + 4
        parts.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="13" '
            f'font-weight="600" fill="{TEXT}">{_esc(label)}</text>'
        )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# График зависимости (линия)
# ---------------------------------------------------------------------------


def line_chart(points: list, x_label: str, y_label: str) -> str:
    """SVG-график зависимости y от x (линия с сеткой, точками и подписями осей)."""
    width, height = 640, 380
    left, right, top, bottom = 60, 22, 20, 46
    plot_w, plot_h = width - left - right, height - top - bottom

    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    if x_max == x_min:
        x_max = x_min + 1
    pad_y = (y_max - y_min) * 0.1 or 1.0
    y_min, y_max = min(y_min - pad_y, 0), y_max + pad_y

    def px(x):
        return left + (x - x_min) / (x_max - x_min) * plot_w

    def py(y):
        return top + (y_max - y) / (y_max - y_min) * plot_h

    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="График зависимости" xmlns="http://www.w3.org/2000/svg">'
    ]

    for tx in _nice_ticks(x_min, x_max):
        gx = px(tx)
        parts.append(f'<line x1="{gx:.1f}" y1="{top}" x2="{gx:.1f}" '
                     f'y2="{height - bottom}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{height - bottom + 16}" text-anchor="middle" '
                     f'font-size="11" fill="{TEXT}">{_esc(fmt(tx))}</text>')
    for ty in _nice_ticks(y_min, y_max):
        gy = py(ty)
        parts.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{width - right}" '
                     f'y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{left - 8}" y="{gy + 4:.1f}" text-anchor="end" '
                     f'font-size="11" fill="{TEXT}">{_esc(fmt(ty))}</text>')

    # Оси.
    parts.append(f'<line x1="{left}" y1="{height - bottom}" x2="{width - right}" '
                 f'y2="{height - bottom}" stroke="{AXIS}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" '
                 f'stroke="{AXIS}" stroke-width="1.5"/>')

    # Заливка области под линией.
    area = (
        f"M{px(xs[0]):.1f},{py(ys[0]):.1f} "
        + " ".join(f"L{px(x):.1f},{py(y):.1f}" for x, y in points[1:])
        + f" L{px(xs[-1]):.1f},{py(y_min):.1f} L{px(xs[0]):.1f},{py(y_min):.1f} Z"
    )
    parts.append(f'<path d="{area}" fill="{ACCENT}" fill-opacity="0.08" stroke="none"/>')

    # Линия и точки.
    path = " ".join(
        f"{'M' if i == 0 else 'L'}{px(x):.1f},{py(y):.1f}" for i, (x, y) in enumerate(points)
    )
    parts.append(f'<path d="{path}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>')
    if len(points) <= 14:
        for x, y in points:
            parts.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="3" '
                         f'fill="{ACCENT}"/>')

    # Итоговая точка с подписью.
    last_x, last_y = xs[-1], ys[-1]
    annotation = f"{y_label.split(',')[0].strip()} = {fmt(last_y)}"
    parts.append(f'<circle cx="{px(last_x):.1f}" cy="{py(last_y):.1f}" r="5" '
                 f'fill="{VERTEX}"/>')
    parts.append(
        f'<text x="{px(last_x) - 10:.1f}" y="{py(last_y) - 12:.1f}" text-anchor="end" '
        f'font-size="12" font-weight="600" fill="{VERTEX}">{_esc(annotation)}</text>'
    )

    # Названия осей.
    parts.append(
        f'<text x="{left + plot_w / 2:.1f}" y="{height - 8}" text-anchor="middle" '
        f'font-size="12" fill="{TEXT}">{_esc(x_label)}</text>'
    )
    parts.append(
        f'<text x="16" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="12" '
        f'fill="{TEXT}" transform="rotate(-90, 16, {top + plot_h / 2:.1f})">'
        f'{_esc(y_label)}</text>'
    )

    parts.append("</svg>")
    return "".join(parts)


def render_chart(chart: dict) -> str:
    """Рендерит визуализацию по описанию из services.formulas."""
    if not chart:
        return ""
    if chart.get("kind") == "line":
        return line_chart(chart["points"], chart["x_label"], chart["y_label"])
    return figure_chart(chart)
