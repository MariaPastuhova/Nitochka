import math
from .geometry import Point, Curve, Path, SVGCanvas, Line


class TshirtBuilder:
    def __init__(self, measurements: dict):
        self.m = measurements

    def build(self):
        Дтс = self.m['Дтс']  # длина спины до талии
        Впрз = self.m['Впрз']  # высота проймы задняя
        Длб = self.m['Длб']  # длина до линии бедер
        Сг3 = self.m['Сг3']  # полуобхват груди
        Шп = self.m['Шп']  # ширина плеча
        Сш = self.m['Сш']  # полуобхват шеи
        Дтп = self.m['Дтп']  # длина переда до талии
        Сб = self.m['Сб']  # полуобхват бедер
        Оп = self.m['Оп']  # обхват плеча
        Др = self.m['Др']  # длина рукава
        Ди = self.m.get('Ди', 65)  # длина изделия

        # Прибавки
        Пг = self.m['Пг']
        Пспр = self.m['Пспр']
        Пб = self.m['Пб']
        Пшгс = self.m['Пшгс']
        Пвгс = self.m['Пвгс']
        Пдтс = self.m['Пдтс']
        Пт = self.m['Пт']
        Поп = self.m['Поп']

        # ========== 2. БАЗИСНАЯ СЕТКА ==========

        # 1. АТ = Дтс + 1
        AT = Дтс + 1

        # 2. АГ = Впрз + Пспр
        AG = Впрз + Пспр

        # 3. ТБ = Длб
        TB = Длб

        # 4. ТТ' = 1.5 (отвод средней линии спинки)
        TT_offset = 1.5

        # 5. Г'Г1 = Сг3 + Пг
        G_G1 = Сг3 + Пг

        # 6. Г'Г1/2 (положение бокового шва)
        G2_x = G_G1 / 2

        # 7. Г3Г4 = 1/4 (Сг3 + Пг) + 1
        G3G4 = (Сг3 + Пг) / 4 + 1
        G3G4_half = G3G4 / 2

        # Базовые точки сетки
        A = Point(0, 0)  # А - верх спинки
        G = Point(0, AG)  # Г - линия проймы
        T = Point(TT_offset, AT)  # Т - линия талии с отводом
        B = Point(TT_offset, AT + TB)  # Б - линия бедер

        # ========== 3. ПОСТРОЕНИЕ СПИНКИ ==========
        back_path = Path()

        # АА2 = 1/3Сш + Пшгс
        AA2 = Сш / 3 + Пшгс
        A2 = Point(AA2, 0)

        # А2А21 = 1/3АА2 + Пвгс
        A2A21 = AA2 / 3 + Пвгс
        A21 = Point(AA2, A2A21)

        # Вспомогательная точка для плеча: от А2 вправо 9 см, от 9 см вниз 2 см
        aux_x = AA2 + 9
        aux_y = 2
        aux_point = Point(aux_x, aux_y)

        # А2П1 = Шп (плечо)
        # Направление от А2 к вспомогательной точке
        dx = aux_x - AA2
        dy = aux_y - 0
        length = math.hypot(dx, dy)
        if length > 0:
            dir_x = dx / length
            dir_y = dy / length
        else:
            dir_x, dir_y = 1, 0

        P1_x = AA2 + Шп * dir_x
        P1_y = 0 + Шп * dir_y
        P1 = Point(P1_x, P1_y)

        # Вспомогательные точки проймы спинки
        G3_x = G2_x - G3G4_half
        G3 = Point(G3_x, AG)

        # П2 - точка на вертикали от Г3 на уровне плеча
        P2 = Point(G3_x, P1_y)

        # Г3П3 = Г3П2/3 + 2
        P3_y = P1_y + (AG - P1_y) / 3 + 2
        P3 = Point(G3_x, P3_y)

        # Биссектриса из Г3 = 0,2 * Г3Г4 + 0,5
        bisector_len = 0.2 * G3G4 + 0.5
        # Угол биссектрисы 45 градусов
        bisector_point = Point(G3_x + bisector_len * 0.707, G3.y + bisector_len * 0.707)

        # Кривая горловины спинки
        neck_back = Curve(A, Point(AA2 * 0.6, 0), Point(AA2 * 0.8, A2A21 * 0.5), A21)

        # Кривая проймы спинки
        armhole_back = Curve(P1, Point(P1.x - 3, P3.y), Point(P3.x - 2, P3.y), bisector_point)

        # Линия низа спинки
        H_back = Point(TT_offset, AT + Ди)
        H_back_right = Point(G2_x, AG + Ди)

        # Собираем спинку
        back_path.move_to(A)
        back_path.curve_to(neck_back)
        back_path.line_to(P1)
        back_path.curve_to(armhole_back)
        back_path.line_to(H_back_right)
        back_path.line_to(H_back)
        back_path.close()

        # ========== 4. ПОСТРОЕНИЕ ПЕРЕДА ==========
        front_path = Path()

        # Т1Т11 = 1 (положение линии талии переда)
        T11_offset = 1

        # Т1А11 = Дтп - 1
        A11_y = Дтп - 1
        A11 = Point(0, AT - A11_y)

        # А11А3 = АА2
        A3 = Point(AA2, A11.y)

        # А11А4 = АА2 + 1
        A4 = Point(0, A11.y + AA2 + 1)

        # Вспомогательная точка для плеча переда
        front_aux = Point(AA2 + 9, A11.y + 3)

        # А3П5 = Шп
        dx_f = front_aux.x - A3.x
        dy_f = front_aux.y - A3.y
        len_f = math.hypot(dx_f, dy_f)
        if len_f > 0:
            dir_x_f = dx_f / len_f
            dir_y_f = dy_f / len_f
        else:
            dir_x_f, dir_y_f = 1, 0

        P5_x = A3.x + Шп * dir_x_f
        P5_y = A3.y + Шп * dir_y_f
        P5 = Point(P5_x, P5_y)

        # Биссектриса из Г4 = 0,2 * Г3Г4
        G4_x = G2_x + G3G4_half
        G4 = Point(G4_x, AG)
        front_bisector_len = 0.2 * G3G4
        front_bisector = Point(G4.x - front_bisector_len * 0.707, G4.y + front_bisector_len * 0.707)

        # Кривая горловины переда
        neck_front = Curve(A3,
                           Point(AA2 * 0.6, A11.y + (A4.y - A11.y) * 0.3),
                           Point(AA2 * 0.3, A11.y + (A4.y - A11.y) * 0.7),
                           A4)

        # Кривая проймы переда
        armhole_front = Curve(P5,
                              Point(P5.x + 3, P5.y + 5),
                              Point(front_bisector.x - 2, front_bisector.y - 2),
                              front_bisector)

        # Линия низа переда
        H_front = Point(0, AT + Ди)
        H_front_right = Point(G2_x, AG + Ди)

        # Собираем перед
        front_path.move_to(A11)
        front_path.line_to(A3)
        front_path.curve_to(neck_front)
        front_path.line_to(P5)
        front_path.curve_to(armhole_front)
        front_path.line_to(H_front_right)
        front_path.line_to(H_front)
        front_path.close()

        # ========== 5. ПОСТРОЕНИЕ РУКАВА ==========
        sleeve_path = Path()

        # РР1 = Оп + Поп
        PP1 = Оп + Поп

        # Высота оката
        dpr = math.sqrt((G3G4 / 2) ** 2 + (AG / 2) ** 2) * 2
        Вок = dpr - 5

        # Точки рукава
        P_point = Point(0, 0)
        P1_point = Point(PP1, 0)
        O = Point(PP1 / 2, Вок)

        # Вспомогательные точки для оката
        left_aux = Point(PP1 * 0.2, Вок * 0.7)
        right_aux = Point(PP1 * 0.8, Вок * 0.7)

        # Окат рукава
        cap_left = Curve(P_point, Point(PP1 * 0.1, Вок * 0.4), left_aux, O)
        cap_right = Curve(O, right_aux, Point(PP1 * 0.9, Вок * 0.4), P1_point)

        # Низ рукава
        bottom_left = Point(PP1 * 0.2, Др)
        bottom_right = Point(PP1 * 0.8, Др)

        hem = Curve(bottom_left, Point(PP1 * 0.35, Др), Point(PP1 * 0.65, Др), bottom_right)

        # Боковые линии
        left_seam = Line(P_point, bottom_left)
        right_seam = Line(P1_point, bottom_right)

        # Собираем рукав
        sleeve_path.move_to(P_point)
        sleeve_path.curve_to(cap_left)
        sleeve_path.curve_to(cap_right)
        sleeve_path.line_to(bottom_right)
        sleeve_path.curve_to(hem)
        sleeve_path.line_to(bottom_left)
        sleeve_path.close()

        return {
            'back': back_path,
            'front': front_path,
            'sleeve': sleeve_path,
        }

    def to_svg(self) -> str:
        pattern = self.build()

        canvas = SVGCanvas(width=1100, height=800, margin=60)
        canvas.set_title("Футболка — выкройка")

        text = f"Дтс={self.m['Дтс']:.1f} | Сг3={self.m['Сг3']:.1f} | Шп={self.m['Шп']:.1f} | Др={self.m['Др']:.1f}"
        canvas.set_measurements(text)

        canvas.add_path(pattern['back'], color='#2980b9', fill='rgba(52, 152, 219, 0.1)', stroke_width=2.5)
        canvas.add_path(pattern['front'], color='#27ae60', fill='rgba(46, 204, 113, 0.1)', stroke_width=2.5)
        canvas.add_path(pattern['sleeve'], color='#e67e22', fill='rgba(230, 126, 34, 0.1)', stroke_width=2.5)

        bounds_back = pattern['back'].get_bounds()
        bounds_front = pattern['front'].get_bounds()

        canvas.add_label(Point(bounds_back[0] + 10, bounds_back[1] + 20), "СПИНКА", align='left')
        canvas.add_label(Point(bounds_front[0] + 10, bounds_front[1] + 20), "ПЕРЕД", align='left')

        if pattern['sleeve']:
            bounds_sleeve = pattern['sleeve'].get_bounds()
            canvas.add_label(Point(bounds_sleeve[0] + 10, bounds_sleeve[1] + 20), "РУКАВ", align='left')

        return canvas.render()