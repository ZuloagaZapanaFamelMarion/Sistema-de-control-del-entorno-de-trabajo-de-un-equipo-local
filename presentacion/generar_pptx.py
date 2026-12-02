"""Genera la presentación del proyecto. Ejecutar desde cualquier carpeta."""

from __future__ import annotations

from pathlib import Path

from PIL import Image as PILImage
from pptx import Presentation
from capturas_codigo import generar as generar_capturas
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

WIDTH = 13.333
HEIGHT = 7.5
FONT = "Avenir Next"

BG = RGBColor(0xF6, 0xF3, 0xEE)
INK = RGBColor(0x2A, 0x33, 0x30)
MUTED = RGBColor(0x5C, 0x6A, 0x64)
SAGE = RGBColor(0x5E, 0x86, 0x74)
SAGE_DEEP = RGBColor(0x3E, 0x5C, 0x4E)
SAGE_SOFT = RGBColor(0xE4, 0xEE, 0xE8)
PEACH = RGBColor(0xF4, 0xD8, 0xCB)
PEACH_DEEP = RGBColor(0xB8, 0x74, 0x5E)
CREAM = RGBColor(0xFC, 0xFA, 0xF7)
BLUE = RGBColor(0x4F, 0x7C, 0x84)
BLUE_SOFT = RGBColor(0xD9, 0xE6, 0xE8)
LINE = RGBColor(0xE6, 0xDF, 0xD6)
WHITE = RGBColor(0xFF, 0xFC, 0xF8)

TOTAL = 12


def rgb(shape_fill, color: RGBColor) -> None:
    shape_fill.solid()
    shape_fill.fore_color.rgb = color


def no_line(shape) -> None:
    shape.line.fill.background()


def set_run_font(run, name: str, size: int, color: RGBColor, bold: bool) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.italic = False
    rpr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        element = rpr.find(qn(f"a:{tag}"))
        if element is None:
            element = rpr.makeelement(qn(f"a:{tag}"))
            rpr.append(element)
        element.set("typeface", name)


def add_shape(slide, kind, x, y, w, h, fill: RGBColor, radius: float | None = None):
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    rgb(shape.fill, fill)
    no_line(shape)
    shape.shadow.inherit = False
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        shape.adjustments[0] = radius
    return shape


def rect(slide, x, y, w, h, fill: RGBColor, radius: float = 0.08):
    return add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, radius)


def oval(slide, x, y, w, h, fill: RGBColor):
    return add_shape(slide, MSO_SHAPE.OVAL, x, y, w, h, fill)


def write(
    slide,
    x,
    y,
    w,
    h,
    blocks,
    *,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    frame.vertical_anchor = anchor
    for index, block in enumerate(blocks):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = block.get("align", align)
        paragraph.space_before = Pt(block.get("before", 0))
        paragraph.space_after = Pt(block.get("after", 0))
        paragraph.line_spacing = block.get("leading", 1.05)
        run = paragraph.add_run()
        run.text = block["text"]
        set_run_font(
            run,
            block.get("font", FONT),
            block.get("size", 16),
            block.get("color", INK),
            block.get("bold", False),
        )
    return box


def background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def colocar_imagen(slide, ruta: Path, x: float, y: float, max_ancho: float, max_alto: float):
    with PILImage.open(ruta) as imagen:
        ancho_px, alto_px = imagen.size
    escala = min(max_ancho / ancho_px, max_alto / alto_px)
    return slide.shapes.add_picture(
        str(ruta),
        Inches(x),
        Inches(y),
        width=Inches(ancho_px * escala),
    )


def footer(slide, number: int) -> None:
    write(
        slide,
        0.7,
        7.08,
        8,
        0.28,
        [{"text": "Entorno local de trabajo", "size": 11, "color": MUTED}],
    )
    write(
        slide,
        11.3,
        7.08,
        1.3,
        0.28,
        [{"text": f"{number:02d}", "size": 11, "color": MUTED, "align": PP_ALIGN.RIGHT}],
        align=PP_ALIGN.RIGHT,
    )


def kicker(slide, text: str) -> None:
    write(slide, 0.72, 0.38, 8, 0.32, [{"text": text, "size": 13, "color": SAGE, "bold": True}])


def title(slide, text: str, y: float = 0.72, h: float = 0.95, size: int = 30) -> None:
    write(
        slide,
        0.7,
        y,
        11.9,
        h,
        [{"text": text, "size": size, "color": INK, "bold": True, "leading": 0.98}],
    )


def new_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    return slide


def slide_portada(prs: Presentation) -> None:
    slide = new_slide(prs)
    oval(slide, 10.7, -1.35, 3.6, 3.6, PEACH)
    oval(slide, -1.15, 5.85, 2.5, 2.5, SAGE_SOFT)
    write(
        slide,
        0.75,
        0.42,
        7.6,
        0.3,
        [{"text": "Paradigmas de programación", "size": 14, "color": SAGE, "bold": True}],
    )
    write(
        slide,
        0.75,
        0.78,
        7.8,
        0.78,
        [
            {"text": "Docente: Luis Enrique Cuevas Tenorio", "size": 15, "color": INK, "after": 2},
            {"text": "Alumna: Famel Marion Zuloaga Zapana", "size": 15, "color": INK, "after": 2},
            {"text": "Código: U23319316", "size": 15, "color": MUTED},
        ],
    )
    write(
        slide,
        0.72,
        1.78,
        8.0,
        2.05,
        [
            {
                "text": "Sistema de control de equipos, cuentas y cupos",
                "size": 34,
                "color": INK,
                "bold": True,
                "leading": 0.96,
            }
        ],
    )
    write(
        slide,
        0.74,
        4.05,
        7.4,
        0.7,
        [
            {
                "text": "para un equipo local de trabajo",
                "size": 22,
                "color": SAGE_DEEP,
                "bold": True,
            }
        ],
    )
    write(
        slide,
        0.74,
        4.9,
        7.2,
        1.15,
        [
            {
                "text": "El administrador ve cuatro equipos y un servidor, y recibe la alerta antes de que alguien se quede sin espacio.",
                "size": 16,
                "color": MUTED,
                "leading": 1.15,
            }
        ],
    )
    rect(slide, 8.85, 1.85, 3.75, 4.15, CREAM, 0.1)
    write(
        slide,
        9.15,
        2.1,
        3.2,
        0.4,
        [{"text": "Tres partes", "size": 13, "color": MUTED, "bold": True}],
    )
    pieces = [
        (SAGE, "01", "Funcional", "Calcula la ocupación"),
        (BLUE, "02", "Lógico", "Decide avisos y préstamos"),
        (PEACH_DEEP, "03", "Multiparadigma", "Muestra el tablero"),
    ]
    top = 2.65
    for color, number, name, detail in pieces:
        oval(slide, 9.2, top + 0.08, 0.28, 0.28, color)
        write(slide, 9.62, top - 0.02, 2.6, 0.32, [{"text": name, "size": 16, "color": INK, "bold": True}])
        write(slide, 9.62, top + 0.32, 2.6, 0.3, [{"text": detail, "size": 13, "color": MUTED}])
        top += 0.95


def slide_problema(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "La problemática")
    title(slide, "El control del entorno vive en la memoria de una persona", h=1.15, size=28)
    causas = [
        ("01", "Los cupos se revisan cuando una cuenta ya no puede guardar."),
        ("02", "El préstamo de un equipo no queda registrado."),
        ("03", "Dos personas pueden creer que la misma máquina es suya."),
        ("04", "El aviso llega cuando el trabajo ya se detuvo."),
    ]
    positions = [(0.72, 2.15), (6.85, 2.15), (0.72, 4.05), (6.85, 4.05)]
    for (x, y), (number, text) in zip(positions, causas):
        rect(slide, x, y, 5.75, 1.7, CREAM, 0.1)
        write(slide, x + 0.28, y + 0.28, 1.1, 0.4, [{"text": number, "size": 18, "color": PEACH_DEEP, "bold": True}])
        write(
            slide,
            x + 0.28,
            y + 0.75,
            5.15,
            0.7,
            [{"text": text, "size": 16, "color": INK, "leading": 1.08}],
        )
    footer(slide, 2)


def slide_objetivo(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Objetivo general")
    rect(slide, 0.72, 1.7, 0.12, 3.55, SAGE, 0.5)
    write(
        slide,
        1.2,
        1.65,
        10.8,
        2.6,
        [
            {
                "text": "Conocer el estado de los cuatro equipos y de sus cuentas, aplicar las reglas de uso y avisar antes de que se agote el espacio o no queden equipos libres.",
                "size": 30,
                "color": INK,
                "bold": True,
                "leading": 1.08,
            }
        ],
    )
    write(
        slide,
        1.2,
        4.6,
        9.5,
        0.8,
        [
            {
                "text": "Una sola meta, la misma que el problema: el administrador se entera a tiempo.",
                "size": 18,
                "color": MUTED,
            }
        ],
    )
    footer(slide, 3)


def slide_usuarios(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Usuarios y beneficiarios")
    title(slide, "Cuatro personas, un mismo entorno", size=30)
    usuarios = [
        (SAGE, "Administrador", "Opera la consola. Ve el tablero y la alerta antes del bloqueo."),
        (BLUE, "Programador", "Consulta su cuenta. Sabe cuánto espacio le queda y si tiene equipo."),
        (PEACH_DEEP, "Personal de oficina", "Recibe el aviso de cupo y puede liberar espacio a tiempo."),
        (SAGE_DEEP, "Técnico de soporte", "Ve qué máquina está libre y no toma una ya asignada."),
    ]
    x = 0.72
    for color, name, detail in usuarios:
        rect(slide, x, 2.15, 2.9, 3.85, CREAM, 0.1)
        rect(slide, x + 0.28, 2.42, 0.55, 0.1, color, 0.5)
        write(slide, x + 0.28, 2.72, 2.35, 1.05, [{"text": name, "size": 20, "color": INK, "bold": True, "leading": 1.0}])
        write(
            slide,
            x + 0.28,
            3.9,
            2.35,
            1.7,
            [{"text": detail, "size": 15, "color": MUTED, "leading": 1.12}],
        )
        x += 3.12
    footer(slide, 4)


def slide_solucion(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "La solución")
    title(slide, "Una consola que calcula, decide y muestra", size=30)
    pasos = [
        ("1", "Registrar los cuatro equipos, la cuenta, el espacio usado y el cupo."),
        ("2", "Calcular el porcentaje, el espacio libre y el total del servidor."),
        ("3", "Decidir si una persona puede recibir un equipo."),
        ("4", "Avisar al 80 % y marcar alerta crítica al 95 %."),
        ("5", "Mostrar el tablero, o solo la fila de una cuenta."),
    ]
    y = 2.05
    for number, text in pasos:
        oval(slide, 0.78, y, 0.42, 0.42, SAGE_SOFT)
        write(
            slide,
            0.78,
            y + 0.04,
            0.42,
            0.36,
            [{"text": number, "size": 14, "color": SAGE_DEEP, "bold": True, "align": PP_ALIGN.CENTER}],
            align=PP_ALIGN.CENTER,
        )
        write(slide, 1.4, y + 0.04, 7.3, 0.42, [{"text": text, "size": 16, "color": INK}])
        y += 0.78
    rect(slide, 9.15, 2.15, 3.4, 3.9, PEACH, 0.1)
    write(
        slide,
        9.45,
        2.5,
        2.85,
        3.2,
        [
            {"text": "Sin tocar el disco", "size": 18, "color": INK, "bold": True, "after": 12},
            {
                "text": "Los datos son los de la jornada de ejemplo. El programa calcula y decide sobre ellos. No reparte espacio en las máquinas reales.",
                "size": 15,
                "color": SAGE_DEEP,
                "leading": 1.15,
            },
        ],
    )
    footer(slide, 5)


def slide_requerimientos(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Requerimientos funcionales")
    title(slide, "Ocho funciones, cada una comprobable", size=30, h=0.7)
    requisitos = [
        ("RF-01", "Registrar los cuatro equipos y el cupo del servidor."),
        ("RF-02", "Calcular porcentaje y espacio libre de cada cuenta."),
        ("RF-03", "Sumar el uso y el porcentaje del servidor."),
        ("RF-04", "Decidir si una persona puede recibir un equipo."),
        ("RF-05", "Clasificar cada cuenta: normal, aviso o crítica."),
        ("RF-06", "Clasificar el servidor con los mismos umbrales."),
        ("RF-07", "Mostrar el tablero al administrador."),
        ("RF-08", "Mostrar solo la fila de quien consulta."),
    ]
    for index, (code, text) in enumerate(requisitos):
        column = index // 4
        row = index % 4
        x = 0.72 + column * 6.25
        y = 1.95 + row * 1.15
        rect(slide, x, y, 5.95, 1.0, CREAM, 0.12)
        write(slide, x + 0.25, y + 0.28, 1.15, 0.42, [{"text": code, "size": 14, "color": SAGE, "bold": True}])
        write(slide, x + 1.4, y + 0.26, 4.3, 0.5, [{"text": text, "size": 15, "color": INK}])
    footer(slide, 6)


def slide_casos(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Datos de la demostración")
    title(slide, "Dos jornadas, los mismos cuatro equipos", size=30, h=0.7)
    rect(slide, 0.72, 1.9, 7.55, 4.75, CREAM, 0.08)
    write(slide, 1.0, 2.08, 6.9, 0.35, [{"text": "Caso A  ·  servidor de 400 GB", "size": 15, "color": SAGE_DEEP, "bold": True}])
    headers = ["Equipo", "Cuenta", "Uso", "Estado"]
    header_x = [1.0, 2.15, 4.55, 5.85]
    header_w = [1.1, 2.3, 1.2, 2.0]
    for x, w, text in zip(header_x, header_w, headers):
        write(slide, x, 2.55, w, 0.3, [{"text": text, "size": 12, "color": MUTED, "bold": True}])
    rows = [
        ("EQ-01", "ana.rios", "82 %", "aviso", SAGE),
        ("EQ-02", "luis.paz", "96 %", "alerta crítica", PEACH_DEEP),
        ("EQ-03", "maria.sol", "30 %", "normal", BLUE),
        ("EQ-04", "sin cuenta", "0 %", "libre", SAGE_DEEP),
    ]
    y = 3.0
    for equipo, cuenta, uso, estado, color in rows:
        values = [equipo, cuenta, uso, estado]
        for x, w, text in zip(header_x, header_w, values):
            write(
                slide,
                x,
                y,
                w,
                0.38,
                [{"text": text, "size": 15, "color": color if text == estado else INK, "bold": text == estado}],
            )
        y += 0.52
    write(
        slide,
        1.0,
        5.2,
        6.9,
        1.05,
        [
            {
                "text": "Servidor: 208 GB de 400, 52 %, normal. Pedro puede recibir EQ-04.",
                "size": 14,
                "color": MUTED,
                "leading": 1.1,
            }
        ],
    )
    rect(slide, 8.5, 1.9, 4.1, 4.75, BLUE_SOFT, 0.08)
    write(slide, 8.8, 2.15, 3.55, 0.7, [{"text": "Caso B", "size": 20, "color": INK, "bold": True}])
    write(
        slide,
        8.8,
        2.9,
        3.5,
        3.2,
        [
            {
                "text": "El mismo uso. El cupo del servidor baja a 210 GB.",
                "size": 15,
                "color": INK,
                "after": 10,
                "leading": 1.12,
            },
            {
                "text": "208 GB de 210 es 99 %. El servidor queda en alerta crítica.",
                "size": 15,
                "color": INK,
                "after": 10,
                "leading": 1.12,
            },
            {
                "text": "EQ-04 sigue libre, y aun así Pedro no puede recibirlo.",
                "size": 15,
                "color": BLUE,
                "bold": True,
                "leading": 1.12,
            },
        ],
    )
    footer(slide, 7)


def slide_flujo(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Entradas, procesos y resultados")
    title(slide, "El dato entra, se transforma y se muestra", size=28, h=0.7)
    pasos = [
        (SAGE, "Cargar", "Cuatro equipos y el cupo del servidor.", "Se guarda el estado, sin calcular.", "EQ-01 a EQ-04 quedan registrados."),
        (BLUE, "Calcular", "Usado y cupo de cada cuenta.", "Se divide, se resta y se suma.", "82 %, 96 %, 30 % y servidor al 52 %."),
        (PEACH_DEEP, "Decidir", "Porcentajes y un pedido de equipo.", "Se consultan las reglas del equipo.", "Aviso, alerta crítica o permiso."),
        (SAGE_DEEP, "Mostrar", "El estado ya clasificado.", "Se reúne el tablero o una fila.", "Luis en crítica. María ve solo su fila."),
    ]
    x = 0.65
    for color, name, entrada, proceso, resultado in pasos:
        rect(slide, x, 1.95, 3.0, 4.6, CREAM, 0.1)
        rect(slide, x + 0.22, 2.18, 0.7, 0.1, color, 0.5)
        write(slide, x + 0.22, 2.45, 2.55, 0.55, [{"text": name, "size": 20, "color": INK, "bold": True}])
        write(
            slide,
            x + 0.22,
            3.2,
            2.55,
            3.0,
            [
                {"text": "Entrada", "size": 12, "color": color, "bold": True, "after": 2},
                {"text": entrada, "size": 13, "color": INK, "after": 10, "leading": 1.05},
                {"text": "Proceso", "size": 12, "color": color, "bold": True, "after": 2},
                {"text": proceso, "size": 13, "color": INK, "after": 10, "leading": 1.05},
                {"text": "Resultado", "size": 12, "color": color, "bold": True, "after": 2},
                {"text": resultado, "size": 13, "color": INK, "leading": 1.05},
            ],
        )
        x += 3.15
    footer(slide, 8)


def slide_paradigmas(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Los tres paradigmas")
    title(slide, "Cada uno resuelve una parte distinta", size=30, h=0.7)
    cards = [
        (SAGE_SOFT, SAGE_DEEP, "Funcional", "Python", "Porcentaje, espacio libre y total del servidor.", "El mismo dato produce siempre el mismo resultado. La lista original no se modifica."),
        (BLUE_SOFT, BLUE, "Lógico", "Prolog", "Aviso, alerta crítica y permiso para recibir un equipo.", "La política son hechos y reglas. La consulta se deduce, no se escribe un paso por persona."),
        (PEACH, PEACH_DEEP, "Multiparadigma", "Python", "Cargar el estado, llamar a los otros dos y mostrar.", "Une la jornada del administrador: lee, calcula, consulta y escribe el tablero."),
    ]
    x = 0.65
    for fill, accent, name, language, component, why in cards:
        rect(slide, x, 1.95, 3.9, 4.55, fill, 0.1)
        write(slide, x + 0.3, 2.2, 3.3, 0.35, [{"text": language, "size": 13, "color": accent, "bold": True}])
        write(slide, x + 0.3, 2.55, 3.3, 0.55, [{"text": name, "size": 24, "color": INK, "bold": True}])
        write(slide, x + 0.3, 3.3, 3.3, 1.15, [{"text": component, "size": 16, "color": INK, "bold": True, "leading": 1.08}])
        write(slide, x + 0.3, 4.55, 3.3, 1.5, [{"text": why, "size": 14, "color": SAGE_DEEP, "leading": 1.12}])
        x += 4.15
    footer(slide, 9)


def slide_pertinencia(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Pertinencia")
    title(slide, "Por qué encaja, y dónde se detiene", size=30, h=0.7)
    bands = [
        (SAGE_SOFT, SAGE_DEEP, "Funcional", "El porcentaje sale del usado y del cupo, y se comprueba con una división.", "No decide si 82 % es aviso, ni si Pedro puede llevarse un equipo."),
        (BLUE_SOFT, BLUE, "Lógico", "Si el aviso pasa de 80 % a 85 %, cambia la regla. Los cálculos de GB siguen igual.", "No suma los cuatro equipos ni dibuja la pantalla del administrador."),
        (PEACH, PEACH_DEEP, "Multiparadigma", "El administrador tiene un solo lugar para ver equipos, cuentas y alertas.", "Si la consola absorbe fórmulas y reglas, los otros dos dejan de aportar."),
    ]
    y = 1.9
    for fill, accent, name, ventaja, limite in bands:
        rect(slide, 0.72, y, 11.9, 1.5, fill, 0.1)
        write(slide, 1.0, y + 0.22, 2.3, 1.05, [{"text": name, "size": 18, "color": accent, "bold": True}])
        write(
            slide,
            3.4,
            y + 0.18,
            4.4,
            1.15,
            [
                {"text": "Ventaja", "size": 12, "color": accent, "bold": True, "after": 2},
                {"text": ventaja, "size": 13, "color": INK, "leading": 1.05},
            ],
        )
        write(
            slide,
            8.0,
            y + 0.18,
            4.3,
            1.15,
            [
                {"text": "Límite", "size": 12, "color": accent, "bold": True, "after": 2},
                {"text": limite, "size": 13, "color": INK, "leading": 1.05},
            ],
        )
        y += 1.65
    footer(slide, 10)


def slide_codigo_funcional(prs: Presentation, capturas: dict) -> None:
    slide = new_slide(prs)
    kicker(slide, "Paradigma funcional  ·  en el código")
    title(slide, "El porcentaje no modifica los datos", size=28, h=0.62)
    write(
        slide,
        0.72,
        1.42,
        11.8,
        0.32,
        [{"text": "codigo/funcional/calculos.py    ·    RF-02 y RF-03", "size": 14, "color": MUTED}],
    )
    colocar_imagen(slide, capturas["funcional_cuenta"], 0.7, 1.85, 12.0, 3.15)
    colocar_imagen(slide, capturas["funcional_servidor"], 0.7, 5.15, 12.0, 1.75)
    footer(slide, 11)


def slide_codigo_logico(prs: Presentation, capturas: dict) -> None:
    slide = new_slide(prs)
    kicker(slide, "Paradigma lógico  ·  en el código")
    title(slide, "La política queda escrita como reglas", size=28, h=0.62)
    write(
        slide,
        0.72,
        1.42,
        11.8,
        0.32,
        [{"text": "codigo/logico/reglas.pl    ·    RF-04, RF-05 y RF-06", "size": 14, "color": MUTED}],
    )
    colocar_imagen(slide, capturas["logico_estado"], 0.7, 1.9, 7.5, 4.85)
    write(
        slide,
        8.4,
        1.95,
        4.2,
        0.7,
        [{"text": "Puede recibir un equipo", "size": 16, "color": INK, "bold": True}],
    )
    colocar_imagen(slide, capturas["logico_permiso"], 8.4, 2.7, 4.3, 2.3)
    write(
        slide,
        8.4,
        5.2,
        4.2,
        1.4,
        [
            {
                "text": "Libre, sin otro equipo, y el servidor fuera de la alerta crítica.",
                "size": 15,
                "color": MUTED,
                "leading": 1.12,
            }
        ],
    )
    footer(slide, 12)


def slide_codigo_multi(prs: Presentation, capturas: dict) -> None:
    slide = new_slide(prs)
    kicker(slide, "Paradigma multiparadigma  ·  en el código")
    title(slide, "La consola une las dos partes y muestra", size=28, h=0.62)
    write(
        slide,
        0.72,
        1.42,
        11.8,
        0.32,
        [{"text": "codigo/app/servicio.py y codigo/app/consola.py    ·    RF-01, RF-07 y RF-08", "size": 14, "color": MUTED}],
    )
    colocar_imagen(slide, capturas["multi_servicio"], 0.7, 1.9, 12.0, 1.7)
    colocar_imagen(slide, capturas["multi_consola"], 0.7, 3.75, 12.0, 3.05)
    footer(slide, 13)


def slide_codigo(prs: Presentation) -> None:
    slide = new_slide(prs)
    kicker(slide, "Durante la exposición")
    title(slide, "El código se abre en este orden", size=30, h=0.65)
    archivos = [
        (SAGE, "1", "codigo/funcional/calculos.py", "Muestra el porcentaje y el espacio libre. Este archivo no clasifica alertas."),
        (BLUE, "2", "codigo/logico/reglas.pl", "Muestra el 80 %, el 95 % y la regla de puede_recibir."),
        (PEACH_DEEP, "3", "codigo/app/consola.py", "Carga el caso, llama a los otros dos módulos y escribe el tablero."),
    ]
    y = 1.75
    for color, number, path, detail in archivos:
        rect(slide, 0.72, y, 11.9, 1.05, CREAM, 0.12)
        oval(slide, 0.95, y + 0.3, 0.46, 0.46, color)
        write(
            slide,
            0.95,
            y + 0.38,
            0.46,
            0.32,
            [{"text": number, "size": 14, "color": WHITE, "bold": True, "align": PP_ALIGN.CENTER}],
            align=PP_ALIGN.CENTER,
        )
        write(slide, 1.65, y + 0.16, 10.5, 0.36, [{"text": path, "size": 16, "color": INK, "bold": True}])
        write(slide, 1.65, y + 0.52, 10.5, 0.36, [{"text": detail, "size": 14, "color": MUTED}])
        y += 1.18
    rect(slide, 0.72, 5.4, 11.9, 1.35, SAGE_SOFT, 0.1)
    write(
        slide,
        1.0,
        5.58,
        11.3,
        1.05,
        [
            {"text": "python3 consola.py --demo", "size": 18, "color": SAGE_DEEP, "bold": True, "after": 4},
            {
                "text": "Señala a Luis en alerta crítica, a Ana en aviso, el sí de Pedro en el caso A y el no del caso B.",
                "size": 15,
                "color": INK,
            },
        ],
    )
    footer(slide, 14)


def slide_cierre(prs: Presentation) -> None:
    slide = new_slide(prs)
    oval(slide, 11.15, 5.4, 3.1, 3.1, SAGE_SOFT)
    oval(slide, -1.3, -1.2, 2.8, 2.8, PEACH)
    write(
        slide,
        0.85,
        1.7,
        11.2,
        2.1,
        [
            {
                "text": "El aviso llega antes de que el trabajo se detenga.",
                "size": 36,
                "color": INK,
                "bold": True,
                "leading": 1.02,
            }
        ],
    )
    write(
        slide,
        0.88,
        4.15,
        10.5,
        1.5,
        [
            {
                "text": "El cálculo dice cuánto espacio queda. La regla dice si todavía se puede usar. La consola se lo muestra al administrador.",
                "size": 18,
                "color": MUTED,
                "leading": 1.15,
            }
        ],
    )
    write(
        slide,
        0.88,
        6.15,
        8,
        0.4,
        [{"text": "Funcional   ·   Lógico   ·   Multiparadigma", "size": 14, "color": SAGE, "bold": True}],
    )


def construir() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(WIDTH)
    prs.slide_height = Inches(HEIGHT)
    prs.core_properties.title = "Sistema de control de equipos, cuentas y cupos"
    prs.core_properties.subject = "Paradigmas de programación: funcional, lógico y multiparadigma"
    prs.core_properties.author = "Famel Marion Zuloaga Zapana"
    slide_portada(prs)
    slide_problema(prs)
    slide_objetivo(prs)
    slide_usuarios(prs)
    slide_solucion(prs)
    slide_requerimientos(prs)
    slide_casos(prs)
    slide_flujo(prs)
    slide_paradigmas(prs)
    slide_pertinencia(prs)
    capturas = generar_capturas()
    slide_codigo_funcional(prs, capturas)
    slide_codigo_logico(prs, capturas)
    slide_codigo_multi(prs, capturas)
    slide_codigo(prs)
    slide_cierre(prs)
    destino = Path(__file__).resolve().parent / "Entorno-local.pptx"
    prs.save(destino)
    return destino


if __name__ == "__main__":
    print(construir())
