import math
from .geometry import Point, Line, Curve, Path, SVGCanvas


class SkirtBuilder:
    """
    Построение выкройки прямой юбки по методике ЕМКО СЭВ
    """

    def __init__(self, measurements: dict):
        self.m = measurements

    def _calculate_waist_darts(self, waist: float, hips: float) -> tuple:
        """Расчёт вытачек"""
        diff = hips - waist
        side_dart = diff * 0.5
        back_dart = diff * 0.35
        front_dart = diff * 0.15
        return side_dart, back_dart, front_dart

    def build(self):
        """Основное построение выкройки"""

        # Получаем мерки
        waist = self.m['ОТ'] + self.m['ПТ']
        hips = self.m['ОБ'] + self.m['ПБ']
        skirt_length = self.m['ДИ']

        # Ширина полотнищ
        back_width = hips / 2 - 1.5
        front_width = hips / 2 + 1.5

        # Расчёт вытачек
        side_dart, back_dart, front_dart = self._calculate_waist_darts(waist, hips)

        # Высота бёдер
        hip_height = 19 + (self.m.get('Рост', 170) - 170) * 0.1

        # ========== ПОСТРОЕНИЕ ЗАДНЕГО ПОЛОТНИЩА ==========
        back_path = Path()

        # Базовые точки
        T_back = Point(0, 0)
        B_back = Point(back_width, 0)
        H_back = Point(0, skirt_length)
        B1_back = Point(back_width, skirt_length)

        # Задняя вытачка
        back_dart_center_x = back_width * 0.35
        back_dart_length = 14
        back_dart_width = back_dart / 2

        back_dart_top = Point(back_dart_center_x, 0)
        back_dart_bottom = Point(back_dart_center_x, back_dart_length)
        back_dart_left = Point(back_dart_center_x - back_dart_width, 0)
        back_dart_right = Point(back_dart_center_x + back_dart_width, 0)

        # Контур
        back_path.move_to(T_back)
        back_path.line_to(back_dart_left)
        back_path.line_to(back_dart_top)
        back_path.line_to(back_dart_right)
        back_path.line_to(B_back)
        back_path.line_to(B1_back)
        back_path.line_to(H_back)
        back_path.close()

        # ========== ПОСТРОЕНИЕ ПЕРЕДНЕГО ПОЛОТНИЩА ==========
        front_path = Path()

        offset_x = back_width + 3

        T_front = Point(offset_x, 0)
        B_front = Point(offset_x + front_width, 0)
        H_front = Point(offset_x, skirt_length)
        B1_front = Point(offset_x + front_width, skirt_length)

        # Передняя вытачка
        front_dart_center_x = offset_x + front_width * 0.5
        front_dart_length = 10
        front_dart_width = front_dart / 2

        front_dart_top = Point(front_dart_center_x, 0)
        front_dart_bottom = Point(front_dart_center_x, front_dart_length)
        front_dart_left = Point(front_dart_center_x - front_dart_width, 0)
        front_dart_right = Point(front_dart_center_x + front_dart_width, 0)

        # Контур
        front_path.move_to(T_front)
        front_path.line_to(front_dart_left)
        front_path.line_to(front_dart_top)
        front_path.line_to(front_dart_right)
        front_path.line_to(B_front)
        front_path.line_to(B1_front)
        front_path.line_to(H_front)
        front_path.close()

        # ========== ЛИНИЯ БЁДЕР ==========
        hip_line_back = Path()
        hip_line_back.move_to(Point(0, hip_height))
        hip_line_back.line_to(Point(back_width, hip_height))

        hip_line_front = Path()
        hip_line_front.move_to(Point(offset_x, hip_height))
        hip_line_front.line_to(Point(offset_x + front_width, hip_height))

        return {
            'back_panel': back_path,
            'front_panel': front_path,
            'hip_line_back': hip_line_back,
            'hip_line_front': hip_line_front,
        }

    def to_svg(self) -> str:
        """Возвращает SVG"""
        pattern = self.build()

        canvas = SVGCanvas(width=900, height=650, margin=50)
        canvas.set_title("Прямая юбка — выкройка")
        canvas.set_measurements(f"ОТ={self.m['ОТ']:.1f}см, ОБ={self.m['ОБ']:.1f}см, ДИ={self.m['ДИ']:.1f}см")

        canvas.add_path(pattern['back_panel'], color='#2980b9', fill='rgba(52, 152, 219, 0.1)', stroke_width=2.5)
        canvas.add_path(pattern['front_panel'], color='#27ae60', fill='rgba(46, 204, 113, 0.1)', stroke_width=2.5)
        canvas.add_path(pattern['hip_line_back'], color='#e74c3c', stroke_width=1.5, dash_array='5,5')
        canvas.add_path(pattern['hip_line_front'], color='#e74c3c', stroke_width=1.5, dash_array='5,5')

        canvas.add_label(Point(10, 20), "ЗАДНЕЕ ПОЛОТНИЩЕ", align='left')
        canvas.add_label(Point(pattern['back_panel'].get_bounds()[2] + 10, 20), "ПЕРЕДНЕЕ ПОЛОТНИЩЕ", align='left')

        return canvas.render()