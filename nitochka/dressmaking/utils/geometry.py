import math
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Point:
    """Точка на плоскости"""
    x: float
    y: float

    def __add__(self, other: 'Point') -> 'Point':
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: 'Point') -> 'Point':
        return Point(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> 'Point':
        return Point(self.x * scalar, self.y * scalar)

    def distance_to(self, other: 'Point') -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

    def angle_to(self, other: 'Point') -> float:
        """Угол до другой точки в радианах"""
        return math.atan2(other.y - self.y, other.x - self.x)

    def rotate(self, center: 'Point', angle_deg: float) -> 'Point':
        """Поворот точки вокруг центра"""
        angle_rad = math.radians(angle_deg)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        dx = self.x - center.x
        dy = self.y - center.y
        return Point(
            center.x + dx * cos_a - dy * sin_a,
            center.y + dx * sin_a + dy * cos_a
        )

    def mirror_horizontal(self, center_x: float) -> 'Point':
        """Зеркальное отражение по горизонтали"""
        return Point(2 * center_x - self.x, self.y)

    def to_tuple(self) -> Tuple[float, float]:
        return (self.x, self.y)

    def __repr__(self):
        return f"Point({self.x:.2f}, {self.y:.2f})"


class Line:
    """Отрезок"""

    def __init__(self, start: Point, end: Point):
        self.start = start
        self.end = end

    def length(self) -> float:
        return self.start.distance_to(self.end)

    def midpoint(self) -> Point:
        return Point((self.start.x + self.end.x) / 2, (self.start.y + self.end.y) / 2)

    def to_svg(self) -> str:
        return f"M {self.start.x:.2f} {self.start.y:.2f} L {self.end.x:.2f} {self.end.y:.2f}"


class Curve:
    """Кривая Безье 3-го порядка"""

    def __init__(self, p1: Point, p2: Point, p3: Point, p4: Point):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3
        self.p4 = p4

    def point_at(self, t: float) -> Point:
        """Возвращает точку на кривой при t от 0 до 1"""
        t2 = t * t
        t3 = t2 * t
        mt = 1 - t
        mt2 = mt * mt
        mt3 = mt2 * mt

        x = mt3 * self.p1.x + 3 * mt2 * t * self.p2.x + 3 * mt * t2 * self.p3.x + t3 * self.p4.x
        y = mt3 * self.p1.y + 3 * mt2 * t * self.p2.y + 3 * mt * t2 * self.p3.y + t3 * self.p4.y

        return Point(x, y)

    def to_svg_bezier(self) -> str:
        """Преобразует в SVG команду C (кубическая кривая)"""
        return f"C {self.p2.x:.2f} {self.p2.y:.2f}, {self.p3.x:.2f} {self.p3.y:.2f}, {self.p4.x:.2f} {self.p4.y:.2f}"


class Path:
    """Контур выкройки"""

    def __init__(self):
        self.commands = []
        self.current_point = None

    def move_to(self, point: Point):
        self.commands.append(f"M {point.x:.2f} {point.y:.2f}")
        self.current_point = point

    def line_to(self, point: Point):
        self.commands.append(f"L {point.x:.2f} {point.y:.2f}")
        self.current_point = point

    def curve_to(self, curve: Curve):
        self.commands.append(curve.to_svg_bezier())
        self.current_point = curve.p4

    def close(self):
        if self.current_point:
            self.commands.append("Z")

    def to_svg(self) -> str:
        return " ".join(self.commands)

    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Возвращает границы контура"""
        all_points = []
        for cmd in self.commands:
            parts = cmd.split()
            for i, part in enumerate(parts):
                if part in ['M', 'L', 'C', 'Z']:
                    continue
                try:
                    x = float(part)
                    if i + 1 < len(parts):
                        y = float(parts[i + 1])
                        all_points.append((x, y))
                except (ValueError, IndexError):
                    continue

        if not all_points:
            return (0, 0, 100, 100)

        xs = [p[0] for p in all_points]
        ys = [p[1] for p in all_points]

        return (min(xs), min(ys), max(xs), max(ys))


class SVGCanvas:
    """Контейнер для SVG с автоматическим масштабированием"""

    def __init__(self, width: int = 900, height: int = 700, margin: int = 50):
        self.width = width
        self.height = height
        self.margin = margin
        self.paths = []
        self.labels = []
        self.title = ""
        self.measurements_text = ""

    def add_path(self, path: Path, color: str = '#2c3e50', fill: str = 'none', stroke_width: int = 2,
                 dash_array: str = ''):
        """Добавляет контур"""
        self.paths.append({
            'path': path,
            'color': color,
            'fill': fill,
            'stroke_width': stroke_width,
            'dash_array': dash_array
        })

    def add_label(self, point: Point, text: str, align: str = 'left'):
        """Добавляет текстовую метку"""
        self.labels.append({
            'point': point,
            'text': text,
            'align': align
        })

    def set_title(self, title: str):
        self.title = title

    def set_measurements(self, text: str):
        self.measurements_text = text

    def _get_bounds(self) -> Tuple[float, float, float, float]:
        """Находит границы всех контуров"""
        all_bounds = [p['path'].get_bounds() for p in self.paths]
        if not all_bounds:
            return (0, 0, 100, 100)

        min_x = min(b[0] for b in all_bounds)
        min_y = min(b[1] for b in all_bounds)
        max_x = max(b[2] for b in all_bounds)
        max_y = max(b[3] for b in all_bounds)

        return (min_x, min_y, max_x, max_y)

    def _calculate_transform(self, bounds: Tuple[float, float, float, float]) -> Tuple[
        float, float, float, float, float]:
        """Рассчитывает параметры масштабирования"""
        min_x, min_y, max_x, max_y = bounds
        width = max_x - min_x
        height = max_y - min_y

        if width < 0.1:
            width = 100
        if height < 0.1:
            height = 100

        # Доступное пространство
        available_width = self.width - 2 * self.margin
        available_height = self.height - 2 * self.margin - 80  # 80px для заголовков

        # Масштаб
        scale_x = available_width / width
        scale_y = available_height / height
        scale = min(scale_x, scale_y, 3.0)

        # Центрирование
        offset_x = self.margin + (available_width - width * scale) / 2 - min_x * scale
        offset_y = self.margin + 40 + (available_height - height * scale) / 2 - min_y * scale

        return (scale, offset_x, offset_y, width, height)

    def render(self) -> str:
        """Рендерит SVG с автоматическим масштабированием"""
        bounds = self._get_bounds()
        scale, offset_x, offset_y, width, height = self._calculate_transform(bounds)

        # Собираем HTML для путей
        paths_html = []
        for path_data in self.paths:
            original_path = path_data['path']
            original_commands = original_path.commands

            # Масштабируем и сдвигаем каждую команду
            scaled_commands = []
            for cmd in original_commands:
                parts = cmd.split()
                if not parts:
                    continue

                cmd_type = parts[0]
                new_parts = [cmd_type]

                # Парсим координаты
                i = 1
                while i < len(parts):
                    try:
                        x = float(parts[i])
                        if i + 1 < len(parts):
                            y = float(parts[i + 1])
                            new_x = x * scale + offset_x
                            new_y = y * scale + offset_y
                            new_parts.append(f"{new_x:.2f}")
                            new_parts.append(f"{new_y:.2f}")
                            i += 2
                        else:
                            i += 1
                    except (ValueError, IndexError):
                        # Это не число, а буква команды
                        new_parts.append(parts[i])
                        i += 1

                scaled_commands.append(" ".join(new_parts))

            # Стиль
            dash = f' stroke-dasharray="{path_data["dash_array"]}"' if path_data["dash_array"] else ''
            fill = path_data['fill'] if path_data['fill'] != 'none' else 'none'
            paths_html.append(
                f'<path d="{" ".join(scaled_commands)}" fill="{fill}" stroke="{path_data["color"]}" stroke-width="{path_data["stroke_width"]}"{dash} />')

        # Собираем метки
        labels_html = []
        for label in self.labels:
            x = label['point'].x * scale + offset_x
            y = label['point'].y * scale + offset_y
            align = label['align']
            text_anchor = 'start' if align == 'left' else 'end' if align == 'right' else 'middle'
            labels_html.append(
                f'<text x="{x:.2f}" y="{y - 5:.2f}" class="label" text-anchor="{text_anchor}">{label["text"]}</text>')

        # Собираем полный SVG
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="100%" height="100%" style="background: white; border-radius: 10px;">
    <defs>
        <style>
            .title {{ font-family: 'Playfair Display', serif; font-size: 18px; fill: #5d4037; text-anchor: middle; font-weight: 500; }}
            .label {{ font-family: 'EB Garamond', serif; font-size: 11px; fill: #7d6b58; }}
            .measurements {{ font-family: 'EB Garamond', serif; font-size: 11px; fill: #8b7355; text-anchor: middle; }}
        </style>
    </defs>

    <!-- Заголовок -->
    <text x="{self.width / 2}" y="25" class="title">{self.title}</text>

    <!-- Контуры -->
    {chr(10).join(paths_html)}

    <!-- Метки -->
    {chr(10).join(labels_html)}

    <!-- Информация о мерках -->
    <text x="{self.width / 2}" y="{self.height - 15}" class="measurements">{self.measurements_text}</text>
</svg>'''

        return svg