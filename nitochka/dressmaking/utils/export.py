import io
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
from django.http import FileResponse, HttpResponse


def export_svg_to_pdf(svg_string: str, filename: str = "pattern.pdf") -> FileResponse:
    """Конвертирует SVG в PDF"""

    buffer = io.BytesIO()

    drawing = svg2rlg(io.StringIO(svg_string))

    if drawing:
        c = canvas.Canvas(buffer, pagesize=landscape(A4))
        width, height = landscape(A4)

        margin = 40
        available_width = width - 2 * margin
        available_height = height - 2 * margin

        scale_x = available_width / drawing.width if drawing.width > 0 else 1
        scale_y = available_height / drawing.height if drawing.height > 0 else 1
        scale = min(scale_x, scale_y, 2.0)

        drawing.scale(scale, scale)

        drawing.x = (width - drawing.width * scale) / 2
        drawing.y = (height - drawing.height * scale) / 2

        renderPDF.draw(drawing, c, 0, 0)
        c.showPage()
        c.save()

        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=filename)
    else:
        return HttpResponse("Ошибка конвертации SVG в PDF", status=500)


def export_svg_direct(svg_string: str, filename: str = "pattern.svg") -> FileResponse:
    """Прямой экспорт SVG"""

    buffer = io.BytesIO()
    buffer.write(svg_string.encode('utf-8'))
    buffer.seek(0)

    return FileResponse(buffer, as_attachment=True, filename=filename, content_type='image/svg+xml')