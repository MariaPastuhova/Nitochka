from __future__ import annotations

import base64
import io
from collections import Counter
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

SYMBOLS: List[str] = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
    "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T",
]

RGBColor = Tuple[int, int, int]
PaletteItem = Dict[str, object]


def get_context(request) -> Dict[str, object]:
    """
    Собирает контекст для страницы генерации схемы:
    - форма (всегда)
    - результат обработки (если POST и форма валидна).
    """
    from .forms import CrossStitchForm  # отложенный импорт, чтобы избежать циклов

    form = CrossStitchForm(request.POST or None, request.FILES or None)
    result: Dict[str, object] | None = None

    if request.method == "POST" and form.is_valid():
        cleaned = form.cleaned_data

        try:
            width_stitches = _resolve_width(cleaned)
            num_colors = _resolve_num_colors(cleaned)

            processed = process_image(
                image_file=cleaned["image"],
                width_stitches=width_stitches,
                num_colors=num_colors,
            )

            width, height = processed["dimensions"]
            result = {
                "color_image": image_to_base64(processed["color_image"]),
                "pattern_image": image_to_base64(processed["pattern_image"]),
                "combined_image": image_to_base64(processed["combined_image"]),
                "palette_image": image_to_base64(
                    create_palette_image(processed["palette"])
                ),
                "palette": processed["palette"],
                "dimensions": processed["dimensions"],
                "total_stitches": width * height,
            }
        except Exception as exc:  # оставляем общий перехват, чтобы показать пользователю ошибку
            form.add_error(None, f"Ошибка: {exc}")

    return {"form": form, "result": result}


def _resolve_width(cleaned: Dict[str, object]) -> int:
    preset = cleaned.get("width_preset")
    if preset == "custom":
        return int(cleaned["width_custom"])
    return int(preset)  # type: ignore[arg-type]


def _resolve_num_colors(cleaned: Dict[str, object]) -> int:
    preset = cleaned.get("colors_preset")
    if preset == "custom":
        return int(cleaned["colors_custom"])
    return int(preset)  # type: ignore[arg-type]


def get_text_color(color: RGBColor) -> str:
    """Возвращает #ffffff или #000000 в зависимости от яркости фона."""
    r, g, b = color
    brightness = (r * 299 + g * 587 + b * 114) / 1000
    return "#ffffff" if brightness < 128 else "#000000"


def process_image(
    image_file,
    width_stitches: int = 50,
    num_colors: int = 10,
) -> Dict[str, object]:
    """
    Преобразует загруженное изображение в данные для схемы:
    - уменьшенное и квантизованное изображение
    - карты символов и палитра.
    """
    img = Image.open(image_file)

    if img.mode != "RGB":
        img = img.convert("RGB")

    aspect_ratio = img.height / img.width
    height_stitches = int(width_stitches * aspect_ratio)

    img_small = img.resize(
        (width_stitches, height_stitches),
        Image.Resampling.LANCZOS,
    )

    img_quantized = img_small.quantize(
        colors=num_colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    img_rgb = img_quantized.convert("RGB")

    pixels = list(img_rgb.getdata())
    color_counts = Counter(pixels)
    sorted_colors = color_counts.most_common()

    color_to_symbol: Dict[RGBColor, str] = {}
    palette: List[PaletteItem] = []

    for index, (color, count) in enumerate(sorted_colors):
        symbol = SYMBOLS[index] if index < len(SYMBOLS) else str(index)
        color_to_symbol[color] = symbol

        palette.append(
            {
                "symbol": symbol,
                "color": color,
                "hex": "#{:02x}{:02x}{:02x}".format(*color),
                "text_color": get_text_color(color),
                "count": count,
            }
        )

    return {
        "color_image": create_color_scheme(img_rgb, width_stitches, height_stitches),
        "pattern_image": create_pattern_scheme(
            img_rgb, color_to_symbol, width_stitches, height_stitches
        ),
        "combined_image": create_combined_scheme(
            img_rgb, color_to_symbol, width_stitches, height_stitches
        ),
        "palette": palette,
        "dimensions": (width_stitches, height_stitches),
    }


def _draw_grid(
    draw: ImageDraw.ImageDraw,
    width: int,
    height: int,
    cell_size: int,
    major_color: RGBColor,
    minor_color: RGBColor,
    step: int = 10,
) -> None:
    """Рисует сетку с утолщённой линией через каждые `step` клеток."""
    img_width = width * cell_size
    img_height = height * cell_size

    for x in range(width + 1):
        is_major = x % step == 0
        draw.line(
            [(x * cell_size, 0), (x * cell_size, img_height)],
            fill=major_color if is_major else minor_color,
            width=2 if is_major else 1,
        )

    for y in range(height + 1):
        is_major = y % step == 0
        draw.line(
            [(0, y * cell_size), (img_width, y * cell_size)],
            fill=major_color if is_major else minor_color,
            width=2 if is_major else 1,
        )


def create_color_scheme(
    img: Image.Image,
    width: int,
    height: int,
    cell_size: int = 20,
) -> Image.Image:
    """Цветная схема без символов, только сетка и цвета."""
    img_width = width * cell_size
    img_height = height * cell_size
    scheme = Image.new("RGB", (img_width, img_height), "white")
    draw = ImageDraw.Draw(scheme)

    pixels = list(img.getdata())

    for y in range(height):
        for x in range(width):
            color = pixels[y * width + x]
            x0, y0 = x * cell_size, y * cell_size
            draw.rectangle([x0, y0, x0 + cell_size, y0 + cell_size], fill=color)

    _draw_grid(
        draw,
        width,
        height,
        cell_size,
        major_color=(100, 100, 100),
        minor_color=(180, 180, 180),
    )

    return scheme


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def create_pattern_scheme(
    img: Image.Image,
    color_to_symbol: Dict[RGBColor, str],
    width: int,
    height: int,
    cell_size: int = 20,
) -> Image.Image:
    """Схема с символами на светлом фоне."""
    img_width = width * cell_size
    img_height = height * cell_size
    scheme = Image.new("RGB", (img_width, img_height), "white")
    draw = ImageDraw.Draw(scheme)

    font = _load_font(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        size=12,
    )

    pixels = list(img.getdata())

    for y in range(height):
        for x in range(width):
            color = pixels[y * width + x]
            symbol = color_to_symbol.get(color, "?")
            x0, y0 = x * cell_size, y * cell_size

            bg = (250, 250, 250) if (x + y) % 2 == 0 else (240, 240, 240)
            draw.rectangle([x0, y0, x0 + cell_size, y0 + cell_size], fill=bg)

            bbox = draw.textbbox((0, 0), symbol, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            tx = x0 + (cell_size - text_width) // 2
            ty = y0 + (cell_size - text_height) // 2

            draw.text((tx, ty), symbol, fill=(50, 50, 50), font=font)

    _draw_grid(
        draw,
        width,
        height,
        cell_size,
        major_color=(100, 100, 100),
        minor_color=(200, 200, 200),
    )

    return scheme


def create_combined_scheme(
    img: Image.Image,
    color_to_symbol: Dict[RGBColor, str],
    width: int,
    height: int,
    cell_size: int = 20,
) -> Image.Image:
    """Цветная схема с наложенными символами."""
    img_width = width * cell_size
    img_height = height * cell_size
    scheme = Image.new("RGB", (img_width, img_height), "white")
    draw = ImageDraw.Draw(scheme)

    font = _load_font(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        size=12,
    )

    pixels = list(img.getdata())

    for y in range(height):
        for x in range(width):
            color = pixels[y * width + x]
            symbol = color_to_symbol.get(color, "?")
            x0, y0 = x * cell_size, y * cell_size

            # фон — исходный цвет
            draw.rectangle([x0, y0, x0 + cell_size, y0 + cell_size], fill=color)

            # цвет символа в зависимости от яркости
            r, g, b = color
            brightness = (r * 299 + g * 587 + b * 114) / 1000
            text_color = (255, 255, 255) if brightness < 128 else (0, 0, 0)

            bbox = draw.textbbox((0, 0), symbol, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            tx = x0 + (cell_size - text_width) // 2
            ty = y0 + (cell_size - text_height) // 2

            draw.text((tx, ty), symbol, fill=text_color, font=font)

    _draw_grid(
        draw,
        width,
        height,
        cell_size,
        major_color=(60, 60, 60),
        minor_color=(120, 120, 120),
    )

    return scheme


def create_palette_image(
    palette: List[PaletteItem],
    cell_size: int = 40,
) -> Image.Image:
    """Рисует картинку с палитрой цветов."""
    rows = len(palette)
    img_height = rows * cell_size + 40
    img = Image.new("RGB", (300, img_height), "white")
    draw = ImageDraw.Draw(img)

    font = _load_font(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        size=14,
    )

    draw.text((10, 10), "Палитра цветов:", fill=(0, 0, 0), font=font)

    y_offset = 40
    for item in palette:
        color = item["color"]
        symbol = item["symbol"]
        hex_color = item["hex"]
        count = item["count"]

        draw.rectangle(
            [10, y_offset, 45, y_offset + 35],
            fill=color,
            outline=(0, 0, 0),
        )
        draw.text(
            (60, y_offset + 10),
            f"{symbol} - {hex_color} ({count} шт.)",
            fill=(0, 0, 0),
            font=font,
        )
        y_offset += cell_size

    return img


def image_to_base64(img: Image.Image) -> str:
    """Кодирует картинку в base64 для вставки в <img src="...">."""
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")
