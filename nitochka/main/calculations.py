import math


# ============ ЮБКИ ============
def calculate_sun_skirt(waist, length):
    """Юбка-солнце"""
    try:
        waist = float(waist)
        length = float(length)

        r1 = waist / (2 * math.pi)  # малый радиус
        r2 = r1 + length  # большой радиус
        hem = 2 * math.pi * r2  # длина подола

        return {
            'type': 'sun_skirt',
            'name': 'Юбка-солнце',
            'parameters': {
                'r1': round(r1, 2),
                'r2': round(r2, 2),
                'hem_length': round(hem, 2),
            },
            'inputs': [
                {'name': 'Обхват талии', 'value': waist, 'unit': 'см'},
                {'name': 'Длина юбки', 'value': length, 'unit': 'см'}
            ]
        }
    except:
        return None


def calculate_pencil_skirt(waist, hips, length):
    """Юбка-карандаш"""
    try:
        waist = float(waist)
        hips = float(hips)
        length = float(length)


        front_width = waist / 4 + 2
        back_width = waist / 4 + 3
        front_length = length
        back_length = length + 2

        return {
            'type': 'pencil_skirt',
            'name': 'Юбка-карандаш',
            'parameters': {
                'front_width': round(front_width, 2),
                'back_width': round(back_width, 2),
                'front_length': round(front_length, 2),
                'back_length': round(back_length, 2),
            },
            'inputs': [
                {'name': 'Обхват талии', 'value': waist, 'unit': 'см'},
                {'name': 'Обхват бедер', 'value': hips, 'unit': 'см'},
                {'name': 'Длина юбки', 'value': length, 'unit': 'см'}
            ]
        }
    except:
        return None


def calculate_half_sun_skirt(waist, length):
    """Юбка-полусолнце"""
    try:
        waist = float(waist)
        length = float(length)

        r1 = waist / math.pi
        r2 = r1 + length
        hem = math.pi * r2

        return {
            'type': 'half_sun_skirt',
            'name': 'Юбка-полусолнце',
            'parameters': {
                'r1': round(r1, 2),
                'r2': round(r2, 2),
                'hem_length': round(hem, 2),
            },
            'inputs': [
                {'name': 'Обхват талии', 'value': waist, 'unit': 'см'},
                {'name': 'Длина юбки', 'value': length, 'unit': 'см'}
            ]
        }
    except:
        return None


# ============ ФУТБОЛКИ ============
def calculate_t_shirt(bust, length, sleeve_length):
    """Простая футболка"""
    try:
        bust = float(bust)
        length = float(length)
        sleeve_length = float(sleeve_length)

        # Упрощенная выкройка футболки
        chest_width = bust / 4 + 4
        neck_width = bust / 8 + 2
        armhole_depth = bust / 6 + 4

        return {
            'type': 't_shirt',
            'name': 'Футболка',
            'parameters': {
                'chest_width': round(chest_width, 2),
                'neck_width': round(neck_width, 2),
                'armhole_depth': round(armhole_depth, 2),
                'total_length': round(length, 2),
                'sleeve_length': round(sleeve_length, 2),
            },
            'inputs': [
                {'name': 'Обхват груди', 'value': bust, 'unit': 'см'},
                {'name': 'Длина изделия', 'value': length, 'unit': 'см'},
                {'name': 'Длина рукава', 'value': sleeve_length, 'unit': 'см'}
            ]
        }
    except:
        return None